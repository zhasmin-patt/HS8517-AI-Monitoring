from sources import *
from model import wape
d=pd.read_csv('history.csv')
d['fx_source']='Team dataset'
q=pd.read_csv('baseline.csv')
results=[]
for file in Path('raw').glob('*.json'):
    row,=json.loads(file.read_text())['data']
    n=next(n for n,c in markets.items() if c==row['reporterCode'])
    m=str(row['period'])
    assert len(trade_rows([row],n,pd.Period(m[:4]+'-'+m[4:],freq='M')))==1
    results.append([n,m[:4]+'-'+m[4:]+'-01',row['primaryValue']])
a=pd.DataFrame(results,columns=['country','target_date','observed'])
z=q.drop(columns='actual').merge(a,validate='one_to_one').rename(columns={'observed':'actual'})
assert len(z)==15
z['gap_pct']=(z.actual/z.forecast-1)*100
z.to_csv('Q1_detail.csv',index=False)
t=z.groupby('country')[['forecast','actual']].sum()
t['gap_pct']=100*(t.actual/t.forecast-1)
t['monthly_WAPE']=[wape(z[z.country==n]) for n in t.index]
print(t.to_string(),wape(z))
t.to_csv('Q1_check.csv')
for _,r in z.iterrows():
    g=d[d.country==r.country]
    x=g.iloc[-1][['country','country_code','iso3','income_level','is_reexport_hub']].to_dict()
    x.update(month=r.target_date[:7],import_value=r.actual,exchange_rate=1 if r.country=='USA' else None,fx_source='USD reference' if r.country=='USA' else 'Unavailable')
    d=pd.concat([d,pd.DataFrame([x])],ignore_index=True)
d['date']=pd.to_datetime(d.month)
fxfile=Path('raw_fx/frankfurter_USD_2026Q1.json')
if fxfile.exists(): d=apply_frankfurter(d,json.loads(fxfile.read_text()))
d=fx_features(d).drop(columns='date')
d.to_csv('snapshot.csv',index=False)
