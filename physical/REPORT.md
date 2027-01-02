# Western Canadian natural gas: basis and physical fundamentals

Alberta–Henry Hub pricing, pipeline corridors, storage and Kitimat LNG | Data snapshot 1 January 2027

## 1. Regional price differentials

![Historical price differentials](outputs/01_basis.png)

| Quarter | AECO 5A minus HH spot (USD/MMBtu) | AECO 7A minus NYMEX last day (USD/MMBtu) |
|---|---:|---:|
| 2024 Q3 | −1.611 | −1.494 |
| 2025 Q3 | −2.567 | −2.350 |
| 2026 Q2 | −1.772 | −1.810 |
| 2026 Q3 | −1.757 | −1.849 |

The Q3 2026 spot basis improved US$0.810/MMBtu year over year: AECO 5A rose US$0.656 while Henry Hub fell US$0.153. From Q2 to Q3 the spot basis improved only US$0.015; the settlement discount widened US$0.039. Both Q3 2026 discounts remained wider than Q3 2024.

The longer monthly series uses Alberta's official royalty reference price, converted to USD/MMBtu, minus EIA Henry Hub spot (118 paired months). It is not the AECO 5A index. Across the 11 matched quarterly observations, the Alberta reference and 5A prices correlate at 0.96, with MAE US$0.155/MMBtu and mean reference-minus-5A difference −US$0.127. The two series are retained separately.

[Exact AECO observations](outputs/quarterly_5a_7a.csv) · [Reference-price comparison](outputs/reference_vs_5a.csv) · [Monthly panel](outputs/monthly_panel.csv)

## 2. Space — transport constraints and tariff economics

The CER daily dataset contains 27,482 observations across seven selected key points from January 2016 through September 2026. Corridor-level headroom matters more than a sum of network capacities: many points are connected in series.

![Reported NGTL capacity and actual throughput](outputs/02_pipeline_capacity.png)

| September 2026 | Capacity (Bcf/d) | Flow (Bcf/d) | Utilization | Days ≥95% |
|---|---:|---:|---:|---:|
| NGTL East Gate | 5.06 | 4.89 | 96.6% | 18/30 |
| NGTL West Gate | 3.13 | 2.45 | 78.3% | 1/30 |
| NGTL upstream of James River | 13.91 | 11.89 | 85.5% | 0/30 |
| Alliance Border | 1.56 | 1.52 | 97.5% | 20/30 |
| Foothills Kingsgate | 3.05 | 2.34 | 76.6% | 0/30 |
| Foothills Monchy | 2.05 | 0.34 | 16.6% | 0/30 |
| Westcoast Huntingdon Export | 1.64 | 0.83 | 50.6% | 0/30 |

East Gate and Alliance were close to their reported capacity, while other selected outlets had more reported headroom. Capacity is the operator's reporting value; utilization can exceed 100% and does not establish that a shipper can obtain incremental capacity.

**Capacity changes.** Identify daily reported-capacity reductions of at least 10% against the prior 30-day median, then compare monthly price gaps. East Gate flags five monthly observations (four April changes in 2017–20 and November 2021). Their average Alberta reference–HH differential is −US$1.347/MMBtu vs −US$1.593 in 112 other months. This monthly screen does not support a simple “reported capacity drop means wider basis” rule. Capacity updates are not verified maintenance events; testing interruptible-service curtailments requires actual operational notices and aligned daily AECO prices.

[Daily observed flows](data/flow_daily.csv.gz) · [Monthly aggregation](outputs/pipeline_monthly.csv) · [Capacity screen](outputs/capacity_drop_comparison.csv) · [CER NGTL profile](https://apps.cer-rec.gc.ca/PPS/en/pipeline-profiles/ngtl)

### June 2026 transport cost case

| Input | Value |
|---|---:|
| Alberta royalty reference (June) | C$1.37/GJ |
| Kingsgate reported export unit value (June) | C$1.85/GJ |
| Unmatched observed difference | C$0.48/GJ |
| NGTL average Group 1 FT-D demand rate, June 1 | C$6.58/GJ/month |

For a daily contracted volume Q, the monthly demand charge is C$6.58 × Q. Delivered volume is Q × days × utilization. The resulting delivery-charge equivalents are:

![Pipeline demand cost utilization sensitivity](outputs/05_transport_cost.png)

| Assumed shipper capacity utilization | Effective NGTL delivery charge (CAD/GJ) |
|---|---:|
| 100% | 0.219 |
| 75% | 0.292 |
| 50% | 0.439 |

Firm contracts turn throughput shortfalls into a higher average fixed cost per unit delivered. A short-run incremental shipment against an existing firm reservation has different marginal economics from booking a new contract; interruptible service has different availability and tariff terms.

The Alberta reference and export unit value are monthly averages for different transaction populations. Group 1 is an average NGTL delivery-rate category, not a route-specific Kingsgate tariff or full-path cost. Actual physical netback requires matched origin and destination prices, receipt/exit rights, downstream charges, surcharges and fuel. The screen illustrates the demand charge only.

[Border export data](data/border_exports.csv) · [CER benchmark toll](data/ngtl_group1_toll.csv) · [Rate filing](https://apps.cer-rec.gc.ca/REGDOCS/Item/View/4660026) · [Sensitivity](outputs/transport_cost_screen.csv)

## 3. Time — storage, refill and price pressure

![Western storage and seasonal anomalies](outputs/03_storage.png)

Alberta, British Columbia and Saskatchewan storage ended October 2026 at 731.18 Bcf, 88.95 Bcf above the mean of the previous five Octobers.

| Injection season (April–October) | March-end stocks (Bcf) | October-end stocks (Bcf) | Net refill (Bcf) |
|---|---:|---:|---:|
| 2024 | 494.66 | 730.71 | 236.05 |
| 2025 | 497.21 | 755.78 | 258.57 |
| 2026 | 520.37 | 731.18 | 210.81 |

Storage offers value by shifting supply from injection season to periods of stronger demand. At an unchanged end-of-season target, a 50 Bcf starting surplus reduces required 183-day refill by 0.27 Bcf/d; actual injection demand also depends on capacity, contract rights and seasonal prices.

![Storage anomalies versus local price and cross-hub differential](outputs/06_storage_price_relationship.png)

| Correlation with storage anomaly | Alberta local reference price | Reference − HH basis |
|---|---:|---:|
| Monthly levels (70 months) | −0.866 | −0.038 |
| Monthly changes (69 months) | −0.449 | +0.069 |

Inventory levels and changes show a much stronger relationship with the local reference price than the cross-hub spread. Henry Hub reflects its own supply-demand balance. In January 2026, the separate GECF AECO series averaged US$1.71 against Henry Hub US$7.72: a −US$6.01/MMBtu differential, partly reflecting the unusually high US benchmark rather than merely weak Canadian gas.

The correlations are descriptive and serially dependent. Monthly observed spot seasons are not a contemporaneous forward curve. Matched seasonal forward quotes and storage tariffs are required for a locked carry estimate.

[Storage refill history](outputs/storage_refill_seasons.csv) · [Physical monthly data](outputs/monthly_panel.csv) · [Statistics Canada data](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=2510008601)

## 4. LNG Canada and the supply response

![Gas production, domestic deliveries and LNG exports](outputs/04_lng_and_balances.png)

The CER records the first Kitimat export in June 2025. By Q3 2026, shipments averaged 1.23 Bcf/d on a gas-equivalent basis.

| July–September average | 2025 | 2026 | Change |
|---|---:|---:|---:|
| Western production (Bcf/d) | 18.83 | 20.08 | +1.26 |
| Domestic consumer deliveries (Bcf/d) | 7.53 | 7.63 | +0.10 |
| International exports (Bcf/d, StatCan) | 6.09 | 6.41 | +0.32 |
| Kitimat LNG shipments (Bcf/d) | 0.49 | 1.23 | +0.74 |
| Net interprovincial outflows (Bcf/d) | 3.80 | 4.08 | +0.28 |
| Net storage additions (Bcf/d) | 1.23 | 1.31 | +0.08 |
| September storage (Bcf) | 742.46 | 724.54 | −17.92 |
| September seasonal anomaly (Bcf) | +140.62 | +102.74 | −37.88 |
| AECO 5A spot basis (USD/MMBtu) | −2.567 | −1.757 | +0.810 |

Western geography = Alberta + British Columbia + Saskatchewan. Kitimat shipments are LNG export gas-equivalent volumes, not Coastal GasLink or liquefaction feedgas nominations. Do not add them to StatCan international exports. Increased LNG shipments absorbed incremental demand, but the increase in marketable production was larger than the shipment increase. End-September storage declined year over year and remained above seasonal normal.

To reconcile the provincial balance, include imports, net interprovincial outflows, pipeline fuel, metering adjustments and storage changes. The accounting remainder after these observed components is −0.31 Bcf/d in Q3 2025 and +0.16 in Q3 2026. Natural gas processing deliveries are not published for all three provinces, so the remainder is shown rather than forcing closure or substituting zeros.

The evidence is consistent with LNG exports improving connectivity while growing production and storage surplus temper the effect. It does not isolate a causal LNG effect or explain every basis move.

[Q3 comparison and balance components](outputs/q3_flow_comparison.csv) · [CER LNG exports](data/lng_exports.csv) · [StatCan source](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=2510008601)

## 5. Forward market view

| Frozen 23 December 2026 | Q1 2027 | Q2 2027 |
|---|---:|---:|
| Alberta December 9 forward benchmark (CAD/GJ) | 2.125 | 1.897 |
| Registered AECO 5A view (CAD/GJ) | 2.10 | 1.55 |
| Registered spot basis (USD/MMBtu) | −1.42 | −1.25 |

The spring thesis was built around persistent storage surplus and production growth. The original March-end storage, April–May production and LNG intake review triggers remain unchanged. Reported LNG shipments must not replace feedgas intake in evaluation.

[Frozen outlook](../Trading_Outlook.md) · [Detailed methodology](METHODS.md) · [Reproduce the analysis](../README.md#reproduce)
