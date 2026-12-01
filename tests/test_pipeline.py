from pathlib import Path

import pandas as pd

from pipeline import extract, clean_rows, grams_to_kg, summarize, load, run

SCRATCH = Path(__file__).resolve().parent / "_scratch"

CSV_TEXT = (
    "species,island,body_mass_g\n"
    "Adelie,Torgersen,3000\n"
    "Adelie,Torgersen,4000\n"
    "Gentoo,Biscoe,5000\n"
)


def reset_scratch():
    """Delete the scratch folder and everything in it, then recreate it empty."""
    remove_scratch()
    SCRATCH.mkdir(parents=True)


def remove_scratch():
    """Delete the scratch folder and everything in it, if it exists."""
    if SCRATCH.exists():
        # Reverse-sorted paths put files before the folders that contain them.
        for path in sorted(SCRATCH.rglob("*"), reverse=True):
            if path.is_dir():
                path.rmdir()
            else:
                path.unlink()
        SCRATCH.rmdir()


def test_extract():
    reset_scratch()
    path = SCRATCH / "in.csv"
    path.write_text(CSV_TEXT)
    df = extract(path)
    assert len(df) == 3
    assert list(df.columns) == ["species", "island", "body_mass_g"]
    assert df.loc[0, "species"] == "Adelie"
    assert df.loc[0, "body_mass_g"] == 3000


def test_grams_to_kg():
    assert grams_to_kg(3750) == 3.75


def test_summarize_averages_by_group():
    df = pd.DataFrame({
        "species": ["Adelie", "Adelie"],
        "island": ["Torgersen", "Torgersen"],
        "body_mass_g": [3000.0, 4000.0],
    })
    expected = [{"species": "Adelie", "island": "Torgersen",
                 "penguin_count": 2, "avg_body_mass_kg": 3.5}]
    assert summarize(df).to_dict("records") == expected


def test_clean_rows_rejects_missing_and_invalid_mass():
    df = pd.DataFrame({
        "species": ["Adelie", "Adelie", "Adelie"],
        "island": ["Dream", "Dream", "Dream"],
        "body_mass_g": ["3000", "NA", "abc"],
    })
    valid, rejected = clean_rows(df)
    expected = [{"species": "Adelie", "island": "Dream", "body_mass_g": 3000.0}]
    assert valid.to_dict("records") == expected
    assert rejected == 2


def test_load():
    reset_scratch()
    summary = pd.DataFrame([{"species": "Adelie", "island": "Torgersen",
                             "penguin_count": 2, "avg_body_mass_kg": 3.5}])
    out = SCRATCH / "sub" / "out.csv"
    load(summary, out)
    lines = out.read_text().splitlines()
    assert lines[0] == "species,island,penguin_count,avg_body_mass_kg"
    assert lines[1] == "Adelie,Torgersen,2,3.5"


def test_complete_pipeline():
    reset_scratch()
    inp, out = SCRATCH / "in.csv", SCRATCH / "out.csv"
    inp.write_text(CSV_TEXT + "Gentoo,Biscoe,NA\n")
    run(inp, out)
    lines = out.read_text().splitlines()
    assert lines == [
        "species,island,penguin_count,avg_body_mass_kg",
        "Adelie,Torgersen,2,3.5",
        "Gentoo,Biscoe,1,5.0",
    ]


test_extract()
test_grams_to_kg()
test_summarize_averages_by_group()
test_clean_rows_rejects_missing_and_invalid_mass()
test_load()
test_complete_pipeline()
remove_scratch()
print("All checks passed")
