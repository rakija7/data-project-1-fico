import pandas as pd
import numpy as np
import sys
from pathlib import Path
import time

REQUIRED = ["species", "island", "body_mass_g"]

def extract(path):
	'''Read the penguins csv file into a dataframe'''
	return pd.read_csv(path)

def clean_rows(df):
	'''Convert body mass to a numeric variable, reject rows that are missing data values'''
	df = df.copy()
	df["body_mass_g"] = pd.to_numeric(df["body_mass_g"], errors="coerce")
	valid = df.dropna(subset=REQUIRED)
	return valid, len(df) - len(valid)

def grams_to_kg(grams):
	'''Convert bodyweight from grams to kilograms'''
	return np.round(grams / 1000, 3)

def summarize(df):
	'''Count penguins per group (species & island) and their average body weights'''
	df = df.assign(body_mass_kg=grams_to_kg(df["body_mass_g"]))
	summary = df.groupby(["species", "island"], as_index=False).agg(
        penguin_count=("species", "size"),
        avg_body_mass_kg=("body_mass_kg", "mean"),)
	summary["avg_body_mass_kg"] = np.round(summary["avg_body_mass_kg"], 3)
	return summary

def load(summary, out_path):
	'''Write out the summarized dataframe to csv file, create output folder if not already'''
	Path(out_path).parent.mkdir(parents=True, exist_ok=True)
	summary.to_csv(out_path, index=False)

def run(in_path="data/penguins_sample.csv", out_path="output/penguin_summary.csv"):
	'''Run the ETL pipeline'''
	start = time.perf_counter()
	df = extract(in_path)
	valid, rejected = clean_rows(df)
	summary = summarize(valid)
	load(summary, out_path)
	elapsed = time.perf_counter()-start
	print(f"Read {len(df)}, rejected {rejected}, wrote {len(summary)} rows " f"to {out_path} in {elapsed:.3f}s")
	
if __name__ == "__main__":
	run(*sys.argv[1:])














