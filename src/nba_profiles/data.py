"""Acquisizione locale, controlli espliciti e costruzione delle caratteristiche."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ID = "Player-additional"
ROLES = ["PG", "SG", "SF", "PF", "C"]
COUNTS = ["G", "GS", "MP", "FG", "FGA", "3P", "3PA", "2P", "2PA",
          "FT", "FTA", "ORB", "DRB", "TRB", "AST", "STL", "BLK", "TOV", "PF", "PTS"]
FEATURES_A = ["PTS36", "AST36", "ORB36", "DRB36", "STL36", "BLK36", "TOV36", "3PA36"]
FEATURES_B = ["AST36", "ORB36", "DRB36", "STL36", "BLK36", "3PAr"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")


def validate_raw(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Restituisce righe giocatore convertite e audit; conserva gli errori, senza imputare."""
    required = [ID, "Player", "Team", "Pos"] + COUNTS
    missing = sorted(set(required) - set(df.columns))
    if missing:
        raise ValueError(f"Colonne obbligatorie assenti: {missing}")
    summary = df["Player"].eq("League Average")
    headers = df["Player"].eq("Player")
    d = df.loc[~(summary | headers)].copy()
    for col in COUNTS:
        d[col] = pd.to_numeric(d[col], errors="coerce")
    issues = {}

    def check(name, mask):
        rows = d.loc[mask, [ID, "Player", "Team"]]
        issues[name] = {"count": len(rows), "rows": rows.fillna("").to_dict("records")}

    check("missing_identity", d[[ID, "Player", "Team", "Pos"]].isna().any(axis=1) |
          d[ID].astype(str).str.strip().isin(["", "-9999"]))
    check("invalid_numeric", ~np.isfinite(d[COUNTS].to_numpy()).all(axis=1))
    check("negative_counts", (d[COUNTS] < 0).any(axis=1))
    check("noninteger_counts", ((d[COUNTS] % 1) != 0).any(axis=1))
    check("invalid_games", (d.G < 1) | (d.G > 82) | (d.GS > d.G))
    check("nonpositive_minutes", d.MP <= 0)
    check("invalid_positions", ~d.Pos.isin(ROLES))
    check("made_gt_attempted", np.logical_or.reduce([
        (d[a] > d[b]).to_numpy() for a, b in [("FG", "FGA"), ("2P", "2PA"), ("3P", "3PA"), ("FT", "FTA")]]))
    for name, valid in {
        "points_identity": d.PTS.eq(d.FT + 2*d["2P"] + 3*d["3P"]),
        "rebounds_identity": d.TRB.eq(d.ORB + d.DRB),
        "field_goals_identity": d.FG.eq(d["2P"] + d["3P"]),
        "field_attempts_identity": d.FGA.eq(d["2PA"] + d["3PA"]),
    }.items():
        check(name, ~valid)
    percentage_checks = {}
    for pct, made, attempted in [("FG%", "FG", "FGA"), ("2P%", "2P", "2PA"),
                                 ("3P%", "3P", "3PA"), ("FT%", "FT", "FTA")]:
        if pct in d:
            p = pd.to_numeric(d[pct], errors="coerce")
            # Mancante con zero tentativi: indefinito, non uguale a zero.
            bad = (p.isna() & (d[attempted] > 0)) | (p.notna() & ~p.between(0, 1))
            check(f"invalid_{pct}", bad)
            percentage_checks[pct] = {
                "missing": int(p.isna().sum()),
                "missing_zero_attempts": int((p.isna() & d[attempted].eq(0)).sum()),
            }
    audit = {"raw_rows": len(df), "raw_columns": len(df.columns),
             "summary_rows_removed": int(summary.sum()), "header_rows_removed": int(headers.sum()),
             "player_rows": len(d), "checks": issues, "percentages": percentage_checks,
             "valid": all(v["count"] == 0 for v in issues.values())}
    return d, audit


def select_season_totals(d: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    selected, discarded = [], []
    for pid, group in d.groupby(ID, sort=False):
        agg = group.loc[group.Team.astype(str).str.fullmatch(r"(?:\d+TM|TOT)")]
        if len(agg) > 1 or (len(group) > 1 and len(agg) != 1):
            raise ValueError(f"ID ambiguo senza un unico totale stagionale: {pid}")
        chosen = agg.index[0] if len(agg) else group.index[0]
        selected.append(chosen)
        discarded.extend(group.index[group.index != chosen])
    players = d.loc[selected].sort_values(ID).set_index(ID)
    if not players.index.is_unique:
        raise ValueError("ID stagionali non unici dopo la selezione")
    removed = d.loc[discarded].copy()
    removed["exclusion_reason"] = "stint_squadra_sostituito_dal_totale_stagionale"
    return players, removed


def filter_players(players: pd.DataFrame, min_games=20, min_minutes=500):
    mask = (players.G >= min_games) & (players.MP >= min_minutes)
    excluded = players.loc[~mask].copy()
    excluded["exclusion_reason"] = ["; ".join(reason for reason, fail in [
        ("minuti_insufficienti", row.MP < min_minutes), ("poche_partite", row.G < min_games)] if fail)
        for row in excluded.itertuples()]
    return players.loc[mask].copy(), excluded


def make_features(players: pd.DataFrame, representation="A", allow_undefined=False) -> pd.DataFrame:
    if (players.MP <= 0).any():
        raise ValueError("Minuti non positivi nel denominatore")
    x = players[["PTS", "AST", "ORB", "DRB", "STL", "BLK", "TOV", "3PA"]].div(players.MP, axis=0)*36
    x.columns = FEATURES_A
    if representation == "B":
        if not allow_undefined and (players.FGA <= 0).any():
            raise ValueError("3PAr indefinito: FGA deve essere positivo")
        x["3PAr"] = players["3PA"] / players.FGA.replace(0, np.nan)
        x = x[FEATURES_B]
        if not x["3PAr"].dropna().between(0, 1).all():
            raise ValueError("3PAr fuori da [0, 1]")
    elif representation != "A":
        raise ValueError(f"Rappresentazione sconosciuta: {representation}")
    if not allow_undefined and not np.isfinite(x.to_numpy()).all():
        raise ValueError("Input mancanti o infiniti")
    return x


def describe_features(x):
    return x.describe(percentiles=[.1, .25, .5, .75, .9]).T
