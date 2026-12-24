# GasBasisLab

AECO minus Henry Hub, January 2024 through September 2026. All spreads in USD/MMBtu. A more negative number means a wider Canadian discount.

The quarterly discount narrowed year over year in Q2 and Q3 2026 but exceeded the corresponding 2024 discount in both quarters. These comparisons cannot establish an LNG Canada effect. The monthly series remains provisional.

## Monthly spot reconstruction

[Henry Hub](https://www.eia.gov/dnav/ng/hist/rngwhhdm.htm) uses the EIA monthly spot series. Each linked AECO price comes from the next GECF Monthly Gas Market Report, North American spot gas prices, monthly paragraph. Use the single month, excluding year-to-date averages. Both series are already in USD/MMBtu. GECF coverage may differ from Peyto 5A.

23 monthly prices have reported figures. For the remaining 10, the last two columns show rough readings from the [December 2026 chart, PDF p. 55](https://www.gecf.org/Portals/0/xBlog/uploads/2026/12/20/GECFMonthlyGasMarketReport-December2026.pdf#page=55). Chart estimates are unsuitable for precise replication and excluded from reported spreads and quarterly results. No quarterly interpolation.

|Month|HH|AECO reported|Basis|AECO approx.|Basis approx.|
|---|---:|---:|---:|---:|---:|
|2024-01|3.18|[2.50](https://www.gecf.org/Portals/0/xBlog/uploads/2025/5/14/mgmr-february-2024.pdf)|-0.68|—|—|
|2024-02|1.72|[1.34](https://www.gecf.org/Portals/0/xBlog/uploads/2025/5/14/mgmr-march-2024.pdf)|-0.38|—|—|
|2024-03|1.49|[1.31](https://www.gecf.org/Portals/0/xBlog/uploads/2025/5/14/mgmr-april-2024.pdf)|-0.18|—|—|
|2024-04|1.60|[1.01](https://www.gecf.org/Portals/0/xBlog/uploads/2025/5/14/mgmr-may-2024.pdf)|-0.59|—|—|
|2024-05|2.12|[0.95](https://www.gecf.org/Portals/0/xBlog/uploads/2025/5/14/mgmr-june-2024.pdf)|-1.17|—|—|
|2024-06|2.54|[0.61](https://www.gecf.org/Portals/0/xBlog/uploads/2025/5/14/mgmr-july-2024.pdf)|-1.93|—|—|
|2024-07|2.07|[0.70](https://www.gecf.org/Portals/0/xBlog/uploads/2025/5/12/mgmr-august-2024%282%29.pdf)|-1.37|—|—|
|2024-08|1.99|[0.49](https://www.gecf.org/Portals/0/xBlog/uploads/2025/5/12/mgmr-september-2024%281%29.pdf)|-1.50|—|—|
|2024-09|2.28|[0.35](https://www.gecf.org/Portals/0/xBlog/uploads/2025/5/12/mgmr-october-2024%281%29.pdf)|-1.93|—|—|
|2024-10|2.20|[0.83](https://www.gecf.org/Portals/0/xBlog/uploads/2025/10/15/mgmr-november-2024.pdf)|-1.37|—|—|
|2024-11|2.12|[1.06](https://www.gecf.org/Portals/0/xBlog/uploads/2025/10/15/mgmr-december-2024%281%29.pdf)|-1.06|—|—|
|2024-12|3.01|[1.33](https://www.gecf.org/Portals/0/xBlog/uploads/2025/5/12/mgmr-january-2025%281%29.pdf)|-1.68|—|—|
|2025-01|4.13|—|—|1.3|~-2.8|
|2025-02|4.19|[1.63](https://www.gecf.org/Portals/0/xBlog/uploads/2025/5/12/mgmr-march-2025%281%29.pdf)|-2.56|—|—|
|2025-03|4.12|[1.55](https://www.gecf.org/Portals/0/xBlog/uploads/2025/5/12/mgmr-april-2025%281%29.pdf)|-2.57|—|—|
|2025-04|3.42|—|—|1.7|~-1.7|
|2025-05|3.12|[1.39](https://www.gecf.org/Portals/0/xBlog/uploads/2025/6/30/mgmr-june-2025.pdf)|-1.73|—|—|
|2025-06|3.02|—|—|0.6|~-2.4|
|2025-07|3.20|[0.56](https://www.gecf.org/Portals/0/xBlog/uploads/2025/8/24/mgmr-august-2025.pdf)|-2.64|—|—|
|2025-08|2.91|[0.54](https://www.gecf.org/Portals/0/xBlog/uploads/2025/10/14/mgmr-september-2025.pdf)|-2.37|—|—|
|2025-09|2.97|[0.24](https://www.gecf.org/Portals/0/xBlog/uploads/2025/10/20/GECFMonthlyGasMarketReport-October2025.pdf)|-2.73|—|—|
|2025-10|3.19|[1.00](https://www.gecf.org/Portals/0/xBlog/uploads/2025/11/17/GECFMonthlyGasMarketReportNovember2025.pdf)|-2.19|—|—|
|2025-11|3.79|[1.67](https://www.gecf.org/Portals/0/xBlog/uploads/2025/12/17/GECFMonthlyGasMarketReportDecember2025.pdf)|-2.12|—|—|
|2025-12|4.26|[2.23](https://www.gecf.org/Portals/0/xBlog/uploads/2026/2/3/GECFMonthlyGasMarketReportJanuary2026.pdf)|-2.03|—|—|
|2026-01|7.72|[1.71](https://www.gecf.org/Portals/0/xBlog/uploads/2026/2/23/GECFMonthlyGasMarketReport-February2026.pdf)|-6.01|—|—|
|2026-02|3.62|[1.31](https://www.gecf.org/Portals/0/xBlog/uploads/2026/3/25/GECFMonthlyGasMarketReport-March2026.pdf)|-2.31|—|—|
|2026-03|3.04|—|—|1.3|~-1.7|
|2026-04|2.77|—|—|1|~-1.8|
|2026-05|2.94|—|—|1.2|~-1.7|
|2026-06|3.15|—|—|1.25|~-1.9|
|2026-07|2.89|—|—|1.1|~-1.8|
|2026-08|2.78|—|—|1|~-1.8|
|2026-09|2.95|—|—|1.1|~-1.9|

## Quarterly replication

Each quarter links to Peyto MD&A, PDF page 6, Benchmark Commodity Prices. Use three-month columns, including prior-year comparatives for 2024. 5A and 7A are quarterly averages in CAD/GJ. FX is Canadian dollars per US dollar. LD is NYMEX Henry Hub last-day settlement in USD/MMBtu. HH is the equal-weight mean of three EIA monthly spot prices. Spot = 5A × 1.055056 / FX − HH. Settlement = 7A × 1.055056 / FX − LD. Use unrounded inputs before display. The two columns differ in both legs and timing. The difference alone cannot isolate a winter spike.

|Quarter|5A|7A|LD|FX|5A USD/MMBtu|HH|Spot|Settlement|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|[2024 Q1](https://www.peyto.com/Files/Financials/2025/Q12025MDA.pdf#page=6)|2.36|1.94|2.41|1.349|1.846|2.130|-0.284|-0.893|
|[2024 Q2](https://www.peyto.com/Files/Financials/2025/Q22025MDA.pdf#page=6)|1.12|1.36|2.04|1.368|0.864|2.087|-1.223|-0.991|
|[2024 Q3](https://www.peyto.com/Files/Financials/2025/Q32025MDA.pdf#page=6)|0.65|0.77|2.09|1.364|0.503|2.113|-1.611|-1.494|
|[2024 Q4](https://www.peyto.com/Files/Financials/2025/Q42025MDA.pdf#page=6)|1.4|1.38|2.79|1.399|1.056|2.443|-1.388|-1.749|
|[2025 Q1](https://www.peyto.com/Files/Financials/2025/Q12025MDA.pdf#page=6)|2.05|1.92|3.65|1.435|1.507|4.147|-2.639|-2.238|
|[2025 Q2](https://www.peyto.com/Files/Financials/2025/Q22025MDA.pdf#page=6)|1.6|1.96|3.44|1.384|1.220|3.187|-1.967|-1.946|
|[2025 Q3](https://www.peyto.com/Files/Financials/2025/Q32025MDA.pdf#page=6)|0.6|0.94|3.07|1.377|0.460|3.027|-2.567|-2.350|
|[2025 Q4](https://www.peyto.com/Files/Financials/2025/Q42025MDA.pdf#page=6)|2.11|2.22|3.55|1.395|1.596|3.747|-2.151|-1.871|
|[2026 Q1](https://www.peyto.com/Files/Financials/2026/Q12026MDA.pdf#page=6)|1.9|2.36|5.04|1.371|1.462|4.793|-3.331|-3.224|
|[2026 Q2](https://www.peyto.com/Files/Financials/2026/Q22026MDA.pdf#page=6)|1.55|1.43|2.9|1.384|1.182|2.953|-1.772|-1.810|
|[2026 Q3](https://www.peyto.com/Files/Financials/2026/Q32026MDA.pdf#page=6)|1.48|1.46|2.95|1.399|1.116|2.873|-1.757|-1.849|

## Reproduce locally

Save this block as reproduce.py alongside README.md and run python3 reproduce.py. Inputs above are manual transcriptions. The script checks every displayed spread and exports CSVs. Blank cells denote missing observations.

```python
from pathlib import Path
import csv, re
rows = [s.strip('|').split('|') for s in Path('README.md').read_text(encoding='utf8').splitlines() if s.startswith(('|20','|[20'))]
months, quarters = rows[:33], rows[33:]
assert len(months)==33 and len(quarters)==11
assert sum(r[2]!='—' for r in months)==23
for i, r in enumerate(months):
    assert r[0]==f'{2024+i//12}-{i%12+1:02d}'
    if r[2]!='—':
        assert f'{float(r[2].split("]")[0][1:])-float(r[1]):.2f}'==r[3]
    else:
        assert '~'+format(float(r[4])-float(r[1]),'.1f')==r[5]
for i,r in enumerate(quarters):
    x,y,z,f=map(float,r[1:5])
    hh=sum(float(m[1]) for m in months[3*i:3*i+3])/3
    k=1.055056/f
    assert [format(v,'.3f') for v in (x*k,hh,x*k-hh,y*k-z)]==r[5:]
for name,data,header in [('monthly',months,'month hh aeco basis approximate_aeco approximate_basis'),('quarterly',quarters,'quarter fiveA sevenA last_day cad_per_usd fiveA_usd hh spot settlement')]:
    with open(name+'.csv','w',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(header.split()+['source'])
        for row in data:
            link=re.search(r'\((https[^)]+)\)', ''.join(row))
            writer.writerow([cell.split(']')[0].lstrip('[~').replace('—','') for cell in row]+[link[1] if link else 'https://www.gecf.org/Portals/0/xBlog/uploads/2026/12/20/GECFMonthlyGasMarketReport-December2026.pdf#page=55'])
```
