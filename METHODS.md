# Reproduction guide

For pipeline, storage and LNG analysis see [physical market methodology](physical/METHODS.md).
Run from this directory with Python 3.10+ using the standard library. Leave assertions enabled.

    python3 reproduce.py
    python3 check.py

The first command builds results/quarterly.csv, results/monthly.csv, results/legacy_readme.md and the dated English brief. The second checks the frozen input manifest and 22 historical spreads and writes results/diagnostic_only.csv. Run both before using the brief. Narrative applies only to this snapshot.

## Provenance
Input CSVs are manual transcriptions migrated from the first edition. URLs identify the original publications. The scripts reproduce calculations offline. File checksums detect later changes but cannot detect an initial transcription error. No automated PDF retrieval is implied.

* raw_peyto.csv uses MD&A PDF page 6, Benchmark Commodity Prices, three-month columns including prior-year comparatives. 5A daily and 7A month-ahead averages are CAD/GJ. Divide by Canadian dollars per US dollar, then multiply by 1.055056 GJ/MMBtu. NYMEX last day is USD/MMBtu.
* raw_monthly.csv includes EIA Henry Hub and GECF AECO spot in USD/MMBtu. GECF reports describe the preceding month under North American spot gas prices. Use the monthly paragraph, not YTD. Ten AECO observations and corresponding spreads remain blank. Spot quarterly basis subtracts the equal-weight mean of three EIA monthly prices from converted Peyto 5A. Settlement subtracts NYMEX last day from converted 7A. Round only final display columns.
* raw_january.csv contains the 21 EIA published January 2024 quotes. The leave-one-out shift equals (full mean minus mean excluding Jan 12) / 3. This calculation holds AECO fixed.
* raw_chart_only.csv is quarantined. Only the auxiliary comparison uses these approximate chart readings. No pricing output or regression uses them.

## Diagnostic
Flag absolute differences of at least USD 0.05/MMBtu before rounding. Six quarters have three reported observations. Five of those six pass. Five more include chart readings, so their apparent agreement is tentative. Q3 2026 is particularly close to the cutoff. In Q1 2024 the reported values 2.50, 1.34 and 1.31 average 1.7167. Weighting by calendar days gives 1.725, still below 1.8458. Calendar weighting alone cannot reconcile the gap. Index definitions, quote calendars and currency conversion timing require matched underlying quotes. Do not substitute the GECF series for 5A.

## DuckDB reproduction

```bash
python3 -m pip install -r requirements.txt
python3 reproduce_sql.py
```

`sql/validate_inputs.sql` checks month/quarter coverage, duplicate keys and numeric inputs. `sql/reconstruct_basis.sql` aggregates the monthly EIA prices, joins the quarterly Peyto data, converts CAD/GJ to USD/MMBtu, and uses prior-year windows to split spot-basis changes into AECO and Henry Hub contributions.

The Python wrapper verifies the input hashes and compares all 33 monthly rows and 22 quarterly spreads against the original reproduction in a temporary directory. It writes `results/sql_monthly.csv`, `results/sql_quarterly.csv` and `results/sql_spot_yoy.csv`. Chart estimates remain excluded from pricing; the 2027 outlook and original reports are unchanged. The SQL pipeline uses the existing transcribed CSVs, not automated document scraping.
