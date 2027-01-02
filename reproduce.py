"""Run from the project root with Python 3.10+."""
import csv
from pathlib import Path
from decimal import Decimal as D
from statistics import mean

def read(path):
    with open(path, newline='', encoding='utf8') as f:
        return list(csv.DictReader(f))

def write(name, fields, rows):
    with open('results/'+name+'.csv','w',newline='',encoding='utf8') as f:
        out = csv.writer(f)
        out.writerow(fields.split())
        out.writerows(rows)

def build():
    Path('results').mkdir(exist_ok=True)
    months = read('raw_monthly.csv')
    hh = {r['month']:D(r['hh']) for r in months}
    monthly = [[r['month'],r['hh'],r['aeco'],D(r['aeco'])-D(r['hh']) if r['aeco'] else ''] for r in months]
    write('monthly','month hh aeco basis',monthly)
    rows = []
    for r in read('raw_peyto.csv'):
        year, quarter = r['quarter'].split(' Q')
        start = 3*int(quarter)-2
        spot = mean(hh[f'{year}-{i:02}'] for i in range(start,start+3))
        scale = D('1.055056')/D(r['cad_per_usd'])
        daily, forward = [D(r[k])*scale for k in ('fiveA','sevenA')]
        ld = D(r['last_day'])
        rows.append([r['quarter']]+[f'{v:.3f}' for v in (daily,spot,daily-spot,forward,ld,forward-ld)])
    write('quarterly','quarter fiveA_usd hh spot sevenA_usd last_day settlement',rows)
    table = '|Quarter|5A|HH spot|Spot basis|7A|NYMEX LD|Settlement basis|\n|---|---:|---:|---:|---:|---:|---:|\n'
    table += '\n'.join('|'+'|'.join(row)+'|' for row in rows)
    Path('results/legacy_readme.md').write_text('# GasBasisLab\n\nWestern Canadian natural gas pricing · 2024 Q1 to 2026 Q3\n\n[Quarterly brief](GasBasisLab-v2.md) · [Frozen 2027 outlook](https://github.com/JOSEPHBWB/GasBasisLab/blob/0f37febe9d2c7b5746921bae9ac3db13f3ea1f4a/Trading_Outlook.md) · [Data and methods](METHODS.md)\n\n## How far did the AECO discount recover?\n\nBoth measures narrowed year over year in Q2 and Q3 2026 but remained wider than in 2024. From Q2 to Q3 the spot discount narrowed by just US$0.015/MMBtu while the settlement discount widened by US$0.039/MMBtu. The evidence does not establish a sustained recovery or an LNG Canada effect.\n\n## AECO minus Henry Hub · US$/MMBtu\n\nSpot pairs AECO 5A with EIA Henry Hub spot. Settlement pairs AECO 7A with NYMEX last day. Negative values indicate a Canadian discount.\n\nRun `python3 reproduce.py` then `python3 check.py` with Python 3.10+. Source URLs appear in the input CSVs. Ten chart estimates are isolated from the spread calculations. The Q1 2024 cross-source discrepancy remains open.\n\n'+table+'\n',encoding='utf8')
    jan = monthly[24]
    note = f"""# AECO–Henry Hub | Quarterly brief
23 December 2026 · USD/MMBtu · Negative basis indicates an AECO discount.

Both discounts narrowed year over year in Q2 and Q3 2026 but remained wider than in 2024. Q2 improved by only $0.195 on spot and $0.136 on settlement using displayed values. From Q2 to Q3, spot basis barely changed and settlement basis weakened. These observations cannot establish a trend or an LNG Canada effect.

{table}

## Winter comparisons
Q1 2026 had the widest spot discount. In January, EIA Henry Hub averaged ${jan[1]} versus GECF AECO at ${jan[2]}, giving ${jan[3]}. This independent monthly comparison uses a different AECO series from the quarterly table.

In Q1 2024, the spot spread exceeded settlement by $0.6085 before rounding. The AECO leg contributed $0.3285 and the Henry Hub leg $0.2800. Omitting the January 12 Henry Hub spike would widen the gap by $0.167 with all other inputs fixed. This sensitivity does not measure the total effect of weather.

## Data quality
Q1 2024 GECF AECO averaged $1.717 versus Peyto 5A at $1.846. The $0.129 discrepancy remains unresolved. No chart readings enter this table. See [methods](METHODS.md) and the source URLs in the input CSVs for replication.
"""
    Path('GasBasisLab-v2.md').write_text(note,encoding='utf8')

if __name__=='__main__':
    build()
