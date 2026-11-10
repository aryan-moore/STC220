"""Verify the game split, feedback windows, and saved descriptive contrasts."""
from pathlib import Path
import hashlib
import json
import sqlite3
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "exploratory_directions"
KEY = ["game_pk", "at_bat_number", "pitch_number"]


def main():
    split = pd.read_csv(OUT / "game_split.csv")
    design = json.loads((OUT / "analysis_design.json").read_text())
    assert split.game_pk.is_unique
    assert len(split) == 2425
    expected_hash = split.game_pk.map(lambda pk: hashlib.sha256(f"{design['salt']}:{pk}".encode()).hexdigest())
    assert expected_hash.eq(split.hash).all()
    sets = {name: set(f.game_pk) for name, f in split.groupby("split")}
    assert sets["exploration"].isdisjoint(sets["training"])
    assert sets["exploration"].isdisjoint(sets["reserved_confirmation"])
    assert sets["training"].isdisjoint(sets["reserved_confirmation"])
    assert len(sets["reserved_confirmation"]) == 483
    model = json.loads((OUT / "location_model.json").read_text())
    assert model["converged"] and model["parameters"] == 15
    audit = pd.read_csv(ROOT / "results" / "pitch_inventory_audit.csv.gz",
        usecols=KEY + ["pitcher", "inning", "inning_topbot", "exclusion_reason"])
    audit = audit[audit.exclusion_reason.eq("included") & audit.game_pk.isin(sets["exploration"])].sort_values(KEY).reset_index(drop=True)
    index = {tuple(row): i for i, row in enumerate(audit[KEY].itertuples(index=False, name=None))}
    ids = list(sets["exploration"])
    with sqlite3.connect((ROOT / "Data" / "MLB.sqlite").as_uri() + "?mode=ro", uri=True) as c:
        a = pd.read_sql_query(f"SELECT game_pk,at_bat_number,pitch_number,is_overturned FROM abs_challenges "
            f"WHERE game_pk IN ({','.join('?' for _ in ids)})", c, params=ids)
    challenge = {tuple(row[:3]): row[3] for row in a.itertuples(index=False, name=None)}
    challenge_positions = {index[key] for key in challenge if key in index}
    w = pd.read_csv(OUT / "feedback_windows.csv.gz")
    used = {1: set(), 3: set(), 5: set()}
    arrays = {f: audit[f].to_numpy() for f in ["game_pk", "pitcher", "inning", "inning_topbot"]}
    for row in w.itertuples(index=False):
        key = (row.game_pk, row.at_bat_number, row.pitch_number)
        assert row.game_pk in sets["exploration"]
        assert row.success == challenge[key]
        i, k = index[key], row.window_k
        window = set(range(i-k, i+k+1))
        assert not (window & used[k]), (key, k)
        assert window & challenge_positions == {i}
        for field, arr in arrays.items():
            assert np.all(arr[i-k:i+k+1] == arr[i]), (key, k, field)
        used[k].update(window)
    for prefix, dimension, reference in [("swing", "minimum_cell_n", 2), ("call", "location_bins", 2)]:
        means = pd.read_csv(OUT / (prefix + "_standardized_rates.csv"))
        contrasts = pd.read_csv(OUT / (prefix + "_contrasts.csv"))
        assert np.isfinite(means[["estimate", "se", "ci_low", "ci_high"]]).all().all()
        for row in contrasts.itertuples(index=False):
            group = int(row.comparison.split()[0])
            subset = means[means.outcome.eq(row.outcome) & means[dimension].eq(getattr(row, dimension))]
            if prefix == "swing":
                subset = subset[subset.definition.eq(row.definition)]
            subset = subset.set_index("group")
            assert abs(row.estimate - (subset.loc[group, "estimate"] - subset.loc[reference, "estimate"])) < 1e-12
    manifest = json.loads((OUT / "run_manifest.json").read_text())
    stat = (ROOT / "Data" / "MLB.sqlite").stat()
    assert (stat.st_size, stat.st_mtime_ns) == (manifest["source_size"], manifest["source_mtime_ns"])
    assert not manifest["reserved_outcomes_used_for_effects"]
    assert len(list((ROOT / "figures" / "exploratory_directions").glob("*.png"))) == 3
    print(f"Verified split isolation, {len(w):,} nonoverlapping feedback windows across three widths, saved contrasts, and unchanged source.")


if __name__ == "__main__":
    main()
