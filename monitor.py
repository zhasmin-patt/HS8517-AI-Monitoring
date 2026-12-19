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
ACTION_TEXT={"verify_trade_data":"verify customs releases and shipment timing",
 "check_local_orders":"check distributor orders and local sales",
 "review_stock_plan":"review planned stock commitments with the manager",
 "check_currency_moves":"verify exchange rates and hedging assumptions",
 "check_trade_rules":"verify the original trade-policy source",
 "routine_monitoring":"continue routine monitoring"}
def allowed_actions(alerts):
    if alerts=="Within rules":return ["routine_monitoring"]
    options=["verify_trade_data","check_local_orders","review_stock_plan"]
    if "Currency move" in alerts:options.append("check_currency_moves")
    if "Trade news" in alerts:options.append("check_trade_rules")
    return options
def qwen_review(data,items):
    flagged=[r for r in data if r['alerts']!="Within rules"]
    focus=flagged if flagged else data
    evidence=[{"country":r["country"],"alerts":r["alerts"],"allowed_actions":allowed_actions(r["alerts"]),
      "headlines":[x["title"] for x in items if x.get("label")=="negative-high" and x["country"]==r["country"]][:3]} for r in focus]
    result=ask('Qwen2.5-1.5B-Instruct','Select exactly one appropriate action per market, in order, from its allowed_actions. Return {"actions":[...]}. Never infer a cause or change the alert status. For a negative outlook, review the stock plan or check local orders.',evidence)
    actions=result["actions"]
    if len(actions)!=len(focus):raise ValueError("Wrong action count")
    if any(a not in e["allowed_actions"] for a,e in zip(actions,evidence)):raise ValueError("Qwen proposed an unsupported action")
    status=f"{len(flagged)} of {len(data)} markets triggered a review rule."
    notes=[f"{r['country']}: {ACTION_TEXT[a]}." for r,a in zip(focus,actions)]
    return status+" "+" ".join(notes)+" This is a draft for human review."
def enable_ai(requested):
    if not requested:
        return False
    try:
        from qwen_local import load_model
        load_model()
        return True
    except Exception as exc:
        print('Local Qwen unavailable; generating a rule-based report:',type(exc).__name__)
        return False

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
    items,coverage=news() if mode in ('monthly','weekly') else ([],{n:'Historical replay; live news not requested' for n in markets})
    ai=enable_ai(ai)
    if ai:
        label(items)
    for n in markets:
        batch=[x for x in items if x['country']==n]
        if batch: coverage[n]+=f'; {sum(x.get("ai_checked",False) for x in batch)}/{len(batch)} Qwen classified; {sum("label" in x for x in batch)}/{len(batch)} screened'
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
        row=dict(country=n,news_coverage=coverage[n],fx_source=g.iloc[-1].get('fx_source','Unavailable'),month=str(t)[:7],actual=y.iloc[-1],expected=ref.forecast,origin=str(ref.date)[:7],gap=gap,wape=round(wape(b),2),mom=pct(y.iloc[-1],y.iloc[-2]),yoy=pct(y.iloc[-1],y.iloc[-13]),fx=fx,growth=gr,change_pp=delta,next3=future.forecast.sum(),alerts=', '.join(alerts) or 'Within rules',history=list(y.tail(12)),future=list(future.forecast),old=list(prev[prev.target_date.isin(y.tail(12).index)].sort_values('date').drop_duplicates('target_date',keep='last').sort_values('target_date').forecast))
        rows.append(row)
    data=[{k:v for k,v in r.items() if k not in ['history','old','future']} for r in rows]
    pd.DataFrame(data).to_csv(directory/'metrics.csv',index=False)
    allfc[allfc.country.isin(markets)].to_csv(directory/'forecasts.csv',index=False)
    summary=''
    if ai:
        try:
            summary=qwen_review(data,items)
        except Exception as exc:print('Qwen summary unavailable:',type(exc).__name__)
    (directory/'news.json').write_text(json.dumps(items,indent=2))
    from report import render
    render(directory,mode,rows,items,summary)
    print(pd.DataFrame(data)[['country','month','gap','growth','alerts']].to_string(index=False))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['demo','monthly','weekly','snapshot'],nargs='?',default='demo')
    p.add_argument('--ai','--qwen',dest='ai',action='store_true',help='Use free local Qwen; install requirements-qwen.txt first')
    a=p.parse_args()
    run(a.mode,a.ai)
