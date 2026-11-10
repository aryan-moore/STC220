"""Independent checks using only exploration games and their saved outputs."""
from pathlib import Path
from bisect import bisect_left
import hashlib
import json
import sqlite3
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results/defensive_inventory"
KEY=["game_pk","at_bat_number","pitch_number"]


def main():
    split=pd.read_csv(ROOT/"results/exploratory_directions/game_split.csv")
    exploration=set(split.loc[split.split.eq("exploration"),"game_pk"])
    reserved=set(split.loc[split.split.eq("reserved_confirmation"),"game_pk"])
    used=set(pd.read_csv(OUT/"queried_game_whitelist.csv").game_pk)
    assert used==exploration and not used&reserved
    p=pd.read_csv(OUT/"exploration_pitch_audit.csv.gz")
    assert set(p.game_pk)<=used and not set(p.game_pk)&reserved
    assert not p.duplicated(KEY).any() and p.inning.between(1,9).all()
    ids=sorted(used)
    with sqlite3.connect((ROOT/"Data/MLB.sqlite").as_uri()+"?mode=ro",uri=True) as c:
        a=pd.read_sql_query(f"SELECT game_pk,at_bat_number,pitch_number,challenge_team,is_overturned "
            f"FROM abs_challenges WHERE game_pk IN ({','.join('?' for _ in ids)})",c,params=ids)
    losses={}
    for r in a[a.is_overturned.eq(0)].itertuples(index=False):
        losses.setdefault((r.game_pk,r.challenge_team),[]).append((r.at_bat_number,r.pitch_number))
    for values in losses.values():values.sort()
    for r in p.itertuples(index=False):
        defense=r.home_team if r.inning_topbot=="Top" else r.away_team
        batting=r.away_team if r.inning_topbot=="Top" else r.home_team
        position=(r.at_bat_number,r.pitch_number)
        assert r.def_inventory==2-bisect_left(losses.get((r.game_pk,defense),[]),position)
        assert r.bat_inventory==2-bisect_left(losses.get((r.game_pk,batting),[]),position)
    counts=pd.read_csv(OUT/"sample_counts.csv")
    border=p[p.swing_opportunity & p.tracked & p.location_score.between(.2,.8)].copy()
    for label,data in [("all_swing_opportunities",p[p.swing_opportunity]),("uncertainty_20_80",border)]:
        for r in counts[counts.definition.eq(label)].itertuples(index=False):
            f=data[data.def_inventory.eq(r.fielding_inventory)]
            assert (len(f),f.game_pk.nunique(),f.batter.nunique(),f.pitcher.nunique())==(r.pitches,r.games,r.hitters,r.pitchers)
    strata=["inning","balls","strikes","bat_inventory","location_bin"]
    border["location_bin"]=np.floor(border.location_score*5).clip(upper=4)
    pair=border[border.def_inventory.isin([0,1])]
    cells=pd.read_csv(OUT/"primary_common_cells.csv")
    retained=cells[cells.retained][strata]
    f=pair.merge(retained,on=strata,validate="many_to_one")
    f["cell"]=pd.factorize(pd.MultiIndex.from_frame(f[strata]))[0]
    q=f.groupby("cell").size()/len(f)
    means=f.groupby(["cell","def_inventory"]).swing.mean().unstack()
    expected=float((q*(means[0]-means[1])).sum())
    effects=pd.read_csv(OUT/"primary_effects.csv")
    base=effects[effects.model.eq("Cell-standardized")].iloc[0]
    assert abs(base.estimate-expected)<1e-12 and base.games==f.game_pk.nunique()
    for name in ["primary_model_sample","within_batter_sample","within_pitcher_sample","specificity_model_sample"]:
        data=pd.read_csv(OUT/(name+".csv"))
        assert set(data.game_pk)<=exploration and data.def_inventory.isin([0,1]).all()
    spec=pd.read_csv(OUT/"specificity_regional_effects.csv").set_index("term")
    contrast=pd.read_csv(OUT/"specificity_contrast.csv").iloc[0]
    assert abs(contrast.estimate-(spec.loc["zero_Borderline","estimate"]-.5*(spec.loc["zero_Inside","estimate"]+spec.loc["zero_Outside","estimate"])))<1e-12
    manifest=json.loads((OUT/"run_manifest.json").read_text())
    assert not manifest["reserved_pitch_records_accessed"] and not manifest["training_records_accessed"]
    st=(ROOT/"Data/MLB.sqlite").stat()
    assert (st.st_size,st.st_mtime_ns)==(manifest["source_size"],manifest["source_mtime_ns"])
    for name,digest in manifest["script_sha256"].items():
        assert hashlib.sha256((ROOT/"analysis"/name).read_bytes()).hexdigest()==digest
    print(f"Verified independent inventories on {len(p):,} pitches, sample counts, pairwise target, specificity contrast, split isolation, and unchanged source.")


if __name__=="__main__":main()
