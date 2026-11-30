"""Controlli sui casi raccontati e sulle scale, indipendenti dall'ottimizzazione K-means."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import pytest
from nba_presentation.data import empirical_percentiles,check_relation,check_profile_names


def test_percentiles_share_the_population_and_handle_ties():
    population=pd.DataFrame({"points":[1.,1.,3.,7.],"assists":[4.,3.,2.,1.]},index=list("ABCD"))
    percentiles=empirical_percentiles(population)
    assert np.allclose(percentiles.points,[37.5,37.5,75,100])
    # Estrarre due persone mantiene la scala del campione; una nuova classifica di coppia la cambierebbe.
    assert percentiles.loc["C","points"] == 75
    assert empirical_percentiles(population.loc[["C","D"]]).loc["C","points"] == 50


def test_percentiles_reject_missing_values():
    with pytest.raises(ValueError,match="mancanti"):
        empirical_percentiles(pd.DataFrame({"points":[1.,np.nan]}))


@pytest.mark.parametrize("relation,left,right",[
    ("same_role_different_profile",{"Pos":"C","cluster":1},{"Pos":"C","cluster":2}),
    ("different_role_same_profile",{"Pos":"PG","cluster":1},{"Pos":"SF","cluster":1}),
    ("same_role_same_profile",{"Pos":"PG","cluster":1},{"Pos":"PG","cluster":1})])
def test_comparison_claims_match_actual_labels(relation,left,right):
    check_relation(pd.Series(left),pd.Series(right),relation)
    invalid_right=pd.Series({"Pos":"PF","cluster":4})
    with pytest.raises(ValueError,match="non corrisponde"):
        check_relation(pd.Series(left),invalid_right,relation)


def test_profile_name_is_rejected_when_anchor_changes():
    z=pd.DataFrame({"AST36":[1.2],"PTS36":[.8]},index=[1])
    cfg={"profiles":[{"cluster":1,"name":"Creazione offensiva","anchor":"AST36","min_anchor_z":.5,"support_min_z":{"PTS36":.5}}]}
    check_profile_names(z,cfg)
    z.loc[1,"AST36"]=-.2
    with pytest.raises(ValueError,match="Nome non sostenuto"):
        check_profile_names(z,cfg)
    z.loc[1,"AST36"]=1.2;z.loc[1,"PTS36"]=-.2
    with pytest.raises(ValueError,match="Descrizione non sostenuta"):
        check_profile_names(z,cfg)
