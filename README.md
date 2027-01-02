# GasBasisLab

Western Canadian natural gas: regional basis, pipeline transportation, storage and LNG exports.

[Physical market report](physical/REPORT.md) · [HTML edition](physical/outputs/GasBasisLab_Report.html) · [Data and methods](physical/METHODS.md) · [Frozen 2027 outlook](Trading_Outlook.md)

## Results at a glance

| Market | Finding |
|---|---|
| **Regional basis** | AECO 5A–Henry Hub narrowed from −US$2.57/MMBtu in Q3 2025 to −US$1.76 in Q3 2026. It remained wider than Q3 2024. |
| **Space** | September 2026 NGTL East Gate averaged 96.6% of reported capacity vs 78.3% at West Gate. Different corridors had different headroom. |
| **Transport economics** | The June 2026 NGTL Group 1 average delivery-demand rate of C$6.58/GJ/month implies C$0.219/GJ at full booked-capacity utilization and C$0.439 at 50%, before other transport costs. |
| **Time** | 2026 April–October net storage refill was 210.8 Bcf, vs 258.6 Bcf in 2025. October 2026 storage was still 89.0 Bcf above seasonal normal. |
| **Fundamentals** | Q3 2026 Kitimat LNG exports increased 0.74 Bcf/d year over year, while western three-province marketable production increased 1.26 Bcf/d. |

## Regional pricing

![Alberta reference price and exact AECO quarterly basis](physical/outputs/01_basis.png)

Monthly Alberta reference prices and Henry Hub, January 2017–October 2026. The Alberta royalty reference is a separate price proxy; quarterly AECO 5A and 7A observations are preserved in their original form.

## Space — pipeline capacity

![NGTL capacity and throughput](physical/outputs/02_pipeline_capacity.png)

| September 2026 | Flow (Bcf/d) | Reported capacity (Bcf/d) | Utilization |
|---|---:|---:|---:|
| NGTL East Gate | 4.89 | 5.06 | 96.6% |
| NGTL West Gate | 2.45 | 3.13 | 78.3% |
| Alliance Border | 1.52 | 1.56 | 97.5% |
| Foothills Kingsgate | 2.34 | 3.05 | 76.6% |

[27,482 daily key-point observations](physical/data/flow_daily.csv.gz) · [Monthly flow and capacity](physical/outputs/pipeline_monthly.csv) · [Pipeline cost screen](physical/outputs/transport_cost_screen.csv)

## Time — storage and seasonal demand

![Western storage levels and anomalies](physical/outputs/03_storage.png)

January 2021–October 2026: storage anomalies were negatively associated with Alberta local reference prices (r = −0.87), but barely associated with the Alberta reference–Henry Hub differential (r = −0.04). Monthly changes show the same contrast: −0.45 vs +0.07.

## Fundamentals — LNG Canada and supply growth

![Western gas production, consumer deliveries and Kitimat LNG exports](physical/outputs/04_lng_and_balances.png)

| Q3 | 2025 | 2026 |
|---|---:|---:|
| Marketable production (Bcf/d) | 18.83 | 20.08 |
| Kitimat LNG shipments (Bcf/d gas equivalent) | 0.49 | 1.23 |
| September storage (Bcf) | 742.46 | 724.54 |
| September storage anomaly (Bcf) | +140.62 | +102.74 |
| AECO 5A–Henry Hub (USD/MMBtu) | −2.57 | −1.76 |

Geography: Alberta, British Columbia and Saskatchewan for production and storage. Kitimat shipments are export volumes, not terminal feedgas. LNG ramp-up coincided with a narrower basis, alongside production growth and persistent excess inventories.

## Forward outlook

On December 23, 2026, the frozen note registered a Q2 2027 AECO 5A view of C$1.55/GJ against a December 9 Alberta forward benchmark of C$1.897/GJ. [Original forecast and review triggers](Trading_Outlook.md).

## Reproduce

```bash
python -m pip install -r requirements.txt
python reproduce.py
python check.py
python reproduce_sql.py
python physical/analyze.py
python -m unittest discover -s physical -p 'test_*.py'
python physical/build_report.py     # optional HTML; requires Pandoc
```

[Price research archive](GasBasisLab-v2.md) · [Legacy price methodology](METHODS.md) · [Physical inputs](physical/data/) · [Outputs](physical/outputs/) · [Analysis code](physical/analyze.py)
