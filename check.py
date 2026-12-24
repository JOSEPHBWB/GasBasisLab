from reproduce import read,write,mean,D
from hashlib import sha256
from pathlib import Path

for line in Path('inputs.sha256').read_text().splitlines():
    digest,path=line.split()
    assert sha256(Path(path).read_bytes()).hexdigest()==digest,path
q=read('results/quarterly.csv')
m=read('results/monthly.csv')
assert [int(D(r[k])*1000) for r in q for k in ('spot','settlement')]==[-284,-893,-1223,-991,-1611,-1494,-1388,-1749,-2639,-2238,-1967,-1946,-2567,-2350,-2151,-1871,-3331,-3224,-1772,-1810,-1757,-1849]
assert [r['month'] for r in m]==[f'{2024+i//12}-{i%12+1:02}' for i in range(33)]
chart={r['month']:r['approximate_aeco'] for r in read('raw_chart_only.csv')}
assert len(chart)==10 and set(chart)=={r['month'] for r in m if not r['aeco']}
for r,raw in zip(m,read('raw_monthly.csv'),strict=True):
    assert all(r[k]==raw[k] for k in ('month','hh','aeco'))
    assert r['basis']==(str(D(r['aeco'])-D(r['hh'])) if r['aeco'] else '')
checks=[]
for i,(r,p) in enumerate(zip(q,read('raw_peyto.csv'),strict=True)):
    assert r['quarter']==p['quarter']==f'{2024+i//4} Q{i%4+1}'
    block=m[3*i:3*i+3]
    count=sum(not x['aeco'] for x in block)
    avg=mean(D(x['aeco'] or chart[x['month']]) for x in block)
    ref=D(p['fiveA'])*D('1.055056')/D(p['cad_per_usd'])
    delta=avg-ref
    checks.append([r['quarter'],count,f'{avg:.4f}',f'{ref:.4f}',f'{delta:.4f}',abs(delta)>=D('.05')])
write('diagnostic_only','quarter estimated_months gecf peyto difference flagged',checks)
print(*checks,sep='\n')
assert [x[0] for x in checks if x[-1]]==['2024 Q1']
d={r['date']:D(r['hh']) for r in read('raw_january.csv')}
full=mean(d.values())
assert len(d)==21 and round(full,2)==D(m[0]['hh'])
d.pop('2024-01-12')
print('HH leave-one-out quarterly shift', (full-mean(d.values()))/3)
print('PASS: 22 spreads, 33 monthly rows, 11 comparisons')
