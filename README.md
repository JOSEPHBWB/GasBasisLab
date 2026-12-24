# GasBasisLab

Western Canadian natural gas pricing · 2024 Q1 to 2026 Q3

[Quarterly brief](GasBasisLab-v2.md) · [Frozen 2027 outlook](https://github.com/JOSEPHBWB/GasBasisLab/blob/0f37febe9d2c7b5746921bae9ac3db13f3ea1f4a/Trading_Outlook.md) · [Data and methods](METHODS.md)

## How far did the AECO discount recover?

Both measures narrowed year over year in Q2 and Q3 2026 but remained wider than in 2024. From Q2 to Q3 the spot discount narrowed by just US$0.015/MMBtu while the settlement discount widened by US$0.039/MMBtu. The evidence does not establish a sustained recovery or an LNG Canada effect.

## AECO minus Henry Hub · US$/MMBtu

Spot pairs AECO 5A with EIA Henry Hub spot. Settlement pairs AECO 7A with NYMEX last day. Negative values indicate a Canadian discount.

Run `python3 reproduce.py` then `python3 check.py` with Python 3.10+. Source URLs appear in the input CSVs. Ten chart estimates are isolated from the spread calculations. The Q1 2024 cross-source discrepancy remains open.

|Quarter|5A|HH spot|Spot basis|7A|NYMEX LD|Settlement basis|
|---|---:|---:|---:|---:|---:|---:|
|2024 Q1|1.846|2.130|-0.284|1.517|2.410|-0.893|
|2024 Q2|0.864|2.087|-1.223|1.049|2.040|-0.991|
|2024 Q3|0.503|2.113|-1.611|0.596|2.090|-1.494|
|2024 Q4|1.056|2.443|-1.388|1.041|2.790|-1.749|
|2025 Q1|1.507|4.147|-2.639|1.412|3.650|-2.238|
|2025 Q2|1.220|3.187|-1.967|1.494|3.440|-1.946|
|2025 Q3|0.460|3.027|-2.567|0.720|3.070|-2.350|
|2025 Q4|1.596|3.747|-2.151|1.679|3.550|-1.871|
|2026 Q1|1.462|4.793|-3.331|1.816|5.040|-3.224|
|2026 Q2|1.182|2.953|-1.772|1.090|2.900|-1.810|
|2026 Q3|1.116|2.873|-1.757|1.101|2.950|-1.849|
