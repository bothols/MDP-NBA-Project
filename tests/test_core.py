from pathlib import Path
import json

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import adjusted_rand_score

from nba_profiles.data import ID, validate_raw, select_season_totals, filter_players, make_features
from nba_profiles.model import align_labels, fit_scaler, fit_kmeans, membership_table
from nba_profiles.validation import permute_columns, check_stability

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def raw():
    return pd.read_csv(ROOT / "data/raw/players_2025_26_totals.csv")


def test_frozen_dataset_and_sample(raw):
    d, audit = validate_raw(raw)
    assert audit["valid"]
    players, removed = select_season_totals(d)
    eligible, excluded = filter_players(players)
    assert (len(raw), len(players), len(removed), len(eligible), len(excluded)) == (734, 582, 151, 377, 205)
    assert players.index.is_unique
    harden = players.loc[players.Player.eq("James Harden")].iloc[0]
    assert (harden.Team, harden.G, harden.PTS) == ("2TM", 70, 1652)
    assert make_features(eligible, "A").index.equals(make_features(eligible, "B").index)


@pytest.mark.parametrize("column,value,check", [
    ("PTS", -1, "negative_counts"), ("FGA", 0, "made_gt_attempted"),
    ("MP", 0, "nonpositive_minutes"), ("G", 83, "invalid_games"),
    ("AST", "non_numero", "invalid_numeric"), ("PTS", 999999, "points_identity"),
    ("Pos", "G-F", "invalid_positions")])
def test_corrupt_inputs_stop_audit(raw, column, value, check):
    damaged = raw.copy()
    damaged[column] = damaged[column].astype(object)
    damaged.loc[0, column] = value
    _, audit = validate_raw(damaged)
    assert not audit["valid"]
    assert audit["checks"][check]["count"] > 0


def test_ambiguous_transfer_is_not_silently_summed(raw):
    d, _ = validate_raw(raw)
    d = d.loc[~d.Team.astype(str).str.fullmatch(r"(?:\d+TM|TOT)")]
    with pytest.raises(ValueError, match="ambiguo"):
        select_season_totals(d)


def test_undefined_shooting_ratio_is_not_zero(raw):
    d, _ = validate_raw(raw)
    players, _ = select_season_totals(d)
    eligible, _ = filter_players(players)
    eligible.iloc[0, eligible.columns.get_loc("FGA")] = 0
    with pytest.raises(ValueError, match="FGA"):
        make_features(eligible, "B")


def test_column_permutation_preserves_each_marginal_and_changes_associations():
    z = np.column_stack([np.arange(100), np.arange(100)*2, -np.arange(100)])
    shuffled = permute_columns(z, np.random.default_rng(7))
    assert np.array_equal(np.sort(z, axis=0), np.sort(shuffled, axis=0))
    assert not np.allclose(np.corrcoef(z.T), np.corrcoef(shuffled.T))
    assert np.array_equal(shuffled, permute_columns(z, np.random.default_rng(7)))


def test_label_renaming_does_not_create_switches():
    reference = np.array([0, 0, 1, 1, 2, 2])
    other = np.array([2, 2, 0, 0, 1, 1])
    aligned, mapping = align_labels(reference, other)
    assert np.array_equal(reference, aligned)
    assert adjusted_rand_score(reference, other) == 1


def test_paired_subsamples_and_inverted_centroids(raw):
    cfg = json.loads((ROOT / "config.json").read_text())
    cfg.update(n_init=2, subsample_repeats=2)
    d, _ = validate_raw(raw)
    players, _ = select_season_totals(d)
    eligible, _ = filter_players(players)
    features = {rep: make_features(eligible, rep) for rep in ["A", "B"]}
    refs = {}
    for rep, x in features.items():
        scaler, z = fit_scaler(x)
        km = fit_kmeans(z, 2, cfg)
        refs[rep] = km.labels_
        table, cz, co, _ = membership_table(x, z, km, eligible, rep, scaler)
        assert co.n.sum() == len(eligible)
        assert (table.distance_margin >= -1e-8).all()
    records, membership = check_stability(features, refs, 2, cfg, progress=lambda _: None)
    assert records.groupby("replicate").shared_ids_sha256.nunique().eq(1).all()
    assert records.n_common.eq(int(.8*len(eligible))).all()
    assert membership.groupby("replicate").player_id.nunique().eq(int(.8*len(eligible))).all()
