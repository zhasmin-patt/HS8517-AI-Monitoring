"""Run from the project folder. The default command is fully offline."""
from model import *
from sources import *
from html import escape
from email.message import EmailMessage
import argparse
def pct(a,b):
    return round(float(100*(a/b-1)),2) if b>0 and pd.notna(a) else None
def check(d):
    if d.duplicated(['country','date']).any() or not np.isfinite(d.import_value).all() or (d.import_value<=0).any():raise ValueError('Duplicate or invalid import observations')
    for n in markets:
        t=d.loc[d.country==n,'date'].sort_values()
        if len(t)<60 or len(pd.date_range(t.min(),t.max(),freq='MS'))!=len(t):raise ValueError('Incomplete months '+n)
def rules(gap,limit,growth,delta,fx,risk):
    reasons=[]
    if abs(gap)>limit:reasons.append('Forecast gap')
    if growth<0:reasons.append('Negative outlook')
    if delta is not None and delta < -10:reasons.append('Growth down >10 pp')
    if fx is not None and abs(fx)>5:reasons.append('Currency move')
    if risk:reasons.append('Trade news')
    return reasons
def run(mode='demo',ai=False):
    cache=Path('live.csv')
    d=pd.read_csv('history.csv' if mode=='demo' else cache if mode!='snapshot' and cache.exists() else 'snapshot.csv')
    d['date']=pd.to_datetime(d.month)
    check(d)
    if mode=='monthly':
        d=update(d)
        check(d)
        d.to_csv('live.tmp',index=False)
        Path('live.tmp').replace(cache)
    items=news() if mode in ('monthly','weekly') else []
    if ai:label(items)
    back=pd.read_csv('backtest.csv',parse_dates=['target_date','date'])
    base=pd.read_csv('baseline.csv',parse_dates=['target_date','date'])
    panel=features(d)
    directory=Path('out')/mode
    directory.mkdir(parents=True,exist_ok=True)
    records=[]
    for n in markets:
        g=d[d.country==n].set_index('date').sort_index()
        t=g.index.max()
        if t>pd.Timestamp('2025-12-01'):
            records.extend(pd.date_range('2026-01-01',t,freq='MS'))
    runs=[base]
    for t in sorted(set(records)):
        file=Path('vintages')/(t.strftime('%Y-%m')+'.csv')
        file.parent.mkdir(exist_ok=True)
        old=pd.read_csv(file,parse_dates=['date','target_date']) if file.exists() else base.iloc[:0]
        needed=set(d.loc[d.date==t,'country'])-set(old.country)
        if needed and mode!='weekly':
            z=forecast(panel,t,2)
            z=z[z.country.isin(needed)].copy()
            z['actual']=np.nan
            old=pd.concat([old,z],ignore_index=True)
            old.to_csv(file,index=False)
        runs.append(old)
    allfc=pd.concat(runs,ignore_index=True)
    rows=[]
    for n in markets:
        g=d[d.country==n].set_index('date').sort_index()
        t=g.index.max()
        y=g.import_value
        b=back[back.country==n]
        f=allfc[allfc.country==n]
        prev=pd.concat([b,f])
        ref=prev[prev.target_date==t].sort_values('date').iloc[-1]
        future=f[f.date==t].sort_values('h')
        if len(future)!=3:raise ValueError('Run monthly before weekly')
        def growth(z):
            return pct(z.forecast.sum(),y.reindex(z.target_date-pd.DateOffset(years=1)).sum()) if len(z)==3 else None
        gr=growth(future)
        prior=growth(f[f.date==t-pd.DateOffset(months=1)])
        delta=round(gr-prior,2) if prior is not None else None
        fx=pct(*g.exchange_rate.iloc[-2:].values[::-1])
        gap=pct(y.iloc[-1],ref.forecast)
        alerts=rules(gap,wape(b),gr,delta,fx,any(x.get('label')=='negative-high' and x['country']==n for x in items))
        row=dict(country=n,month=str(t)[:7],actual=y.iloc[-1],expected=ref.forecast,origin=str(ref.date)[:7],gap=gap,wape=round(wape(b),2),mom=pct(y.iloc[-1],y.iloc[-2]),yoy=pct(y.iloc[-1],y.iloc[-13]),fx=fx,growth=gr,change_pp=delta,next3=future.forecast.sum(),alerts=', '.join(alerts) or 'Within rules',history=list(y.tail(12)),future=list(future.forecast),old=list(prev[prev.target_date.isin(y.tail(12).index)].sort_values('date').drop_duplicates('target_date',keep='last').sort_values('target_date').forecast))
        rows.append(row)
    data=[{k:v for k,v in r.items() if k not in ['history','old','future']} for r in rows]
    pd.DataFrame(data).to_csv(directory/'metrics.csv',index=False)
    allfc[allfc.country.isin(markets)].to_csv(directory/'forecasts.csv',index=False)
    summary=''
    if ai:
        try:
            summary=ask(os.getenv('SUMMARY_MODEL','gpt-6.1-terra'),'Write a concise English reviewer note for an expansion manager. Return {"note":"..."} under 90 words. Compare actual imports with forecasts. Treat news as unconfirmed. Do not infer causes or invent numbers. Suggest what to check before changing stock. Mention stale dates.',[data,[x for x in items if x.get('label') in ['relevant','negative-high']]])['note']
        except Exception:print('Summary unavailable')
    (directory/'news.json').write_text(json.dumps(items,indent=2))
    from report import render
    render(directory,mode,rows,items,summary)
    print(pd.DataFrame(data)[['country','month','gap','growth','alerts']].to_string(index=False))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['demo','monthly','weekly','snapshot'],nargs='?',default='demo')
    p.add_argument('--ai',action='store_true')
    a=p.parse_args()
    run(a.mode,a.ai)
