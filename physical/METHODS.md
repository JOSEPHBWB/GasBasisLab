# Physical data and methods

Snapshot retrieved January 1, 2027; no January 2027 market observations enter the analysis.

| Data | Source | Frequency / coverage |
|---|---|---|
| Alberta royalty reference price | [Alberta Energy and Minerals](https://www.alberta.ca/alberta-natural-gas-reference-price) | Monthly; January 2016–October 2026 |
| Henry Hub spot | [FRED/EIA MHHNGSP](https://fred.stlouisfed.org/series/MHHNGSP) | Monthly; same calendar |
| USD/CAD | [Bank of Canada FXUSDCAD](https://www.bankofcanada.ca/rates/exchange/daily-exchange-rates/) | Daily average; coverage from January 2017 |
| AECO index and NYMEX settlements | Peyto MD&A and original data files | Quarterly, Q1 2024–Q3 2026 |
| Provincial natural gas supply and disposition | [Statistics Canada 25-10-0086-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=2510008601) | Monthly, January 2016–October 2026; Alberta, BC, Saskatchewan |
| Pipeline throughput and capacity | [CER pipeline dataset](https://open.canada.ca/data/en/dataset/dc343c43-a592-4a27-8ee7-c77df56afb34) | Daily, January 2016–September 2026; 7 key points |
| Export unit values | [CER natural gas exports](https://open.canada.ca/data/en/dataset/fa258cb0-2429-4239-be19-e437419dbb3c) | Monthly, Kingsgate, Monchy, Huntingdon |
| Kitimat LNG shipments | [CER LNG exports](https://open.canada.ca/data/en/dataset/4ff317bb-fd06-480d-a14c-3d00837f1c13) | Monthly to October 2026 |
| Pipeline toll | [CER benchmark tolls](https://open.canada.ca/data/en/dataset/e00172b8-35c2-4651-a8c5-13ab30bd7236) | NGTL average Group 1 FT-D rate dated June 1, 2026 |

[Source URLs, original file hashes and prepared snapshots](data/sources.json). Government datasets are extracted to the fixed dates and locations above; source files can be downloaded from their recorded URLs.

## Price definitions

Alberta reference price is a simplified royalty netback field-price measure, not a traded 5A, 7A or AB-NIT index. Convert CAD/GJ with 1.055056 GJ/MMBtu, divided by the mean of available daily CAD/USD quotes for that month. FXUSDCAD starts in 2017, so 2016 cross-hub reference gaps are blank. No interpolation or substitution of chart estimates. The original GECF monthly and Peyto quarterly indices and their checksums are unchanged.

Quarterly AECO 5A spot comparisons follow the legacy methodology using the original quarterly FX and original EIA monthly spot values. Quarterly AECO 7A is compared with NYMEX last-day settlement. Do not conflate those two basis definitions. The monthly reference panel uses a separate price series and FX basis. Price comparison across the 11 quarters is a proxy validation, not index equivalence.

## Flow definitions

The seven CER key points are NGTL East Gate, West Gate and upstream of James River; Foothills Kingsgate and Monchy; Alliance Border; and Westcoast Huntingdon Export. These points are selected for network context; do not sum them as distinct Western export volumes. All selected source daily rows within the date window are included. Monthly utilization is summed throughput divided by summed reported capacity on matched valid days. Invalid capacity or negative flow would be excluded; no selected rows were excluded. Complete-month flags require every calendar day. Reported capacity can be below operational flow. The capacity-drop screen uses a ≥10% reduction vs the prior 30 calendar days' median, requires all days observable and groups complete months by whether at least one day's threshold was met. Reported changes can be seasonal re-ratings or filing changes rather than actual outages.

Conversion: 1,000 m³ = 35,314.6667 cubic feet; Bcf = 10^9 cubic feet. Flow means in Bcf/d. The CER files are quarterly regulatory filings of daily records, not actual daily nomination feeds.

The June 2026 average Group 1 FT-D demand rate is C$6.58 per GJ of contracted daily demand per month. Divide by 30 days times a hypothetical booked-capacity utilization of 100%, 75% or 50%. This is the delivery component for the NGTL group, not a full-path individual tariff. Border export price is a reported average unit value, not a spot quote. Monthly Alberta reference, June Kingsgate export unit value and listed tariff are not matched contracts.

## Physical balance and storage

Use Statistics Canada's published thousands-of-cubic-metres series and sum Alberta, BC and Saskatchewan only if every province reports a value for that component. Source status and vector IDs are archived; missing values stay missing. End stocks and flow components are converted separately. Provincial interprovincial receipts minus deliveries are treated as a net flow across the aggregate, rather than counting internal transfers again. Net storage addition = closing minus opening inventory. The balance remainder excludes processing deliveries where province coverage is missing, and can include storage/reporting timing and incomplete categories; it is not forced to zero. Industrial deliveries do not separately identify power burn.

Seasonal storage normal is a trailing same-calendar-month five-year mean. First available anomaly: January 2021. Correlations use complete paired months and separately compute calendar-month differences. These are contemporaneous descriptive associations, not independent-sample significance tests. April–October refill is measured from March-end to October-end.

CER Kitimat volumes reported in MCF (thousands of cubic feet) are divided by one million for Bcf, then by calendar days for Bcf/d gas equivalent. Before the first reported Kitimat export in June 2025, the Kitimat series is set to zero; missing later months would remain blank. Compare calendar-day-weighted Q3 flow rates. StatCan international exports already include applicable LNG-related recorded exports; the CER Kitimat measure is a separate comparison, not additive or a measure of feedgas.

## Reproduction

```bash
python -m pip install -r requirements.txt
python physical/analyze.py
python -m unittest discover -s physical -p 'test_*.py'
```

The immutable input hashes are checked before analysis. Optional `python physical/prepare_inputs.py --cache path/to/downloads` reconstructs filtered files; `--download` retrieves current source revisions (use a separate working copy for refreshes). The original outlook is evaluated using its original data definitions, not the new proxy series.
