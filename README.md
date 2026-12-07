# Palmer Penguins ETL Pipeline

A containerized ETL pipeline that reads penguin measurements from a CSV and saves the penguin count and average body mass (kg) for each species and island.

![Architecture](assets/architecture.png)

## How it works

- **Extract:** reads `data/penguins_sample.csv` into a pandas DataFrame.
- **Transform:** converts body mass to numeric, rejects rows missing `species`, `island`, or `body_mass_g`, converts grams to kilograms, then groups by species and island.
- **Load:** writes `output/penguin_summary.csv`.

All three stages run in one Docker container. Input and output folders are mounted from the host, so the result persists after the container exits.

## Data
Palmer Penguins ([dataset page](https://allisonhorst.github.io/palmerpenguins/), [CSV](https://raw.githubusercontent.com/allisonhorst/palmerpenguins/main/inst/extdata/penguins.csv)).

Credit: Horst AM, Hill AP, Gorman KB (2020), *palmerpenguins*

Requires Docker (tested with Rancher Desktop, dockerd engine). No host dependencies or environment variables are needed. 

```bash
# Build
docker build -t penguins-etl .

# Run the pipeline
docker run --rm \
  -v "$(pwd)/data:/app/data:ro" \
  -v "$(pwd)/output:/app/output" \
  penguins-etl

# Run the tests (exits with status 1 if any fail)
docker run --rm penguins-etl python tests/test_pipeline.py
```

The run prints `Read 16, rejected 2, wrote 3 rows to output/penguin_summary.csv in 0.123s`, and the tests end with `All checks passed`, and there will be some elapsed time that varies.

# Run without building
```bash
docker run --rm -v "$(pwd)/output:/app/output" ghcr.io/rakija7/penguins-etl:0.1.0
```


## Output

Saved to `output/penguin_summary.csv` on the host. Expected result (also in `expected_output/penguin_summary.csv`):

| species | island | penguin_count | avg_body_mass_kg |
|---|---|---|---|
| Adelie | Dream | 1 | 4.0 |
| Adelie | Torgersen | 4 | 3.562 |
| Gentoo | Biscoe | 9 | 5.128 |

## Tests

`tests/test_pipeline.py` has six checks on small fixed inputs: extraction, gram-to-kg conversion, grouped averages, rejection of missing or invalid mass, loading, and the complete pipeline.

## License

MIT. See `LICENSE`.


