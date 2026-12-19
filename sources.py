"""Public sources; validated trade aggregates, documented FX fallback and news coverage."""
import requests,feedparser,os,json,io,time,math,calendar,re
import pandas as pd
from pathlib import Path
from datetime import datetime,timezone
markets={'USA':842,'Saudi Arabia':682,'Germany':276,'United Kingdom':826,'Malaysia':458}
currencies={'Germany':'EUR','United Kingdom':'GBP','Malaysia':'MYR','Saudi Arabia':'SAR'}
fred={'Germany':'DEXUSEU','United Kingdom':'DEXUSUK','Malaysia':'DEXMAUS','Saudi Arabia':'DEXSAUS'}
def get(url,**params):
    r=requests.get(url,params=params,timeout=25,headers={'User-Agent':'Mozilla/5.0'})
    r.raise_for_status()
    return r

def trade_rows(data,name,month):
    code=markets[name]
    return [r for r in data if str(r.get('period'))==month.strftime('%Y%m') and int(r.get('reporterCode',-1))==code and str(r.get('cmdCode'))=='8517' and r.get('flowCode')=='M' and int(r.get('partnerCode',-1))==0 and int(r.get('partner2Code',-1))==0 and str(r.get('customsCode'))=='C00' and int(r.get('motCode',-1))==0 and r.get('freqCode')=='M' and r.get('typeCode')=='C' and isinstance(r.get('primaryValue'),(int,float)) and math.isfinite(r['primaryValue']) and r['primaryValue']>0]

def fx_features(d):
    d=d.sort_values(['country','date']).reset_index(drop=True)
    g=d.groupby('country').exchange_rate
    fx=100*g.pct_change(fill_method=None)
    mask=d.date>pd.Timestamp('2025-12-01')
    hist=d.loc[~mask,'fx_mom_pct_winsorized']
    d.loc[mask,'fx_mom_pct_winsorized']=fx.clip(hist.min(),hist.max())[mask]
    d.loc[mask,'fx_vol_6m']=fx.groupby(d.country).transform(lambda s:s.rolling(6,min_periods=6).std())[mask]
    return d

def apply_frankfurter(d,records,source="Frankfurter v2 (daily mean)"):
    x=pd.DataFrame(records)
    if x.empty:return d
    x['date']=pd.to_datetime(x.date)
    x=x[(x['base']=='USD')&x.quote.isin(currencies.values())&x.rate.gt(0)]
    x=x.drop_duplicates(['quote','date'])
    x['month']=x.date.dt.to_period('M')
    stats=x.groupby(['quote','month']).rate.agg(['mean','count'])
    # Require reasonable within-month coverage; do not fill with partial observations.
    stats=stats[stats['count']>=15]
    if 'fx_source' not in d:d['fx_source']='Team dataset'
    for name,c in currencies.items():
        if c not in stats.index.get_level_values('quote'):continue
        rate=stats.loc[c,'mean']
        mask=(d.country==name)&(d.date>pd.Timestamp('2025-12-01'))&d.exchange_rate.isna()
        vals=d.loc[mask,'date'].dt.to_period('M').map(rate)
        d.loc[mask,'exchange_rate']=vals
        d.loc[vals.dropna().index,'fx_source']=source
    usa=(d.country=='USA')&(d.date>pd.Timestamp('2025-12-01'))
    d.loc[usa,'fx_source']='USD reference'
    return d

def update(d):
    stop=pd.Timestamp.now().to_period('M')-1
    if 'fx_source' not in d:d['fx_source']='Team dataset'
    for name,code in markets.items():
        g=d[d.country==name].sort_values('date')
        first=g.date.max().to_period('M')+1
        if first>stop:continue
        try:
            periods=pd.period_range(first,stop,freq='M')[:12]
            for month in periods:
                time.sleep(2)
                r=get('https://comtradeapi.un.org/public/v1/preview/C/M/HS',period=month.strftime('%Y%m'),reporterCode=code,cmdCode=8517,flowCode='M',partnerCode=0,partner2Code=0,customsCode='C00',motCode=0)
                rows=trade_rows(r.json()['data'],name,month)
                if len(rows)!=1:
                    print('No unique validated Comtrade observation:',name,month)
                    break
                p=Path('out/live_sources');p.mkdir(parents=True,exist_ok=True)
                (p/f'{code}_{month.strftime("%Y%m")}.json').write_bytes(r.content)
                x=g.iloc[-1][['country','country_code','iso3','income_level','is_reexport_hub']].to_dict()
                x.update(date=month.to_timestamp(),month=str(month),import_value=float(rows[0]['primaryValue']),exchange_rate=1 if name=='USA' else None,fx_source='USD reference' if name=='USA' else 'Unavailable')
                d=pd.concat([d,pd.DataFrame([x])],ignore_index=True)
        except Exception as ex:print('Comtrade unavailable for update',name,type(ex).__name__)
    start=d.loc[d.date>pd.Timestamp('2025-12-01'),'date'].min()
    # Prefer the original FRED series for missing rates; use a free alternative if unavailable.
    for name,series in fred.items():
        mask=(d.country==name)&d.exchange_rate.isna()&(d.date>pd.Timestamp('2025-12-01'))
        if not mask.any():continue
        try:
            r=get('https://fred.stlouisfed.org/graph/fredgraph.csv',id=series,cosd='2026-01-01')
            a=pd.read_csv(io.BytesIO(r.content),index_col=0,parse_dates=True,na_values='.')
            rates=a[series].resample('MS').agg(['mean','count'])
            rate=rates.loc[rates['count']>=15,'mean']
            vals=d.loc[mask,'date'].map(1/rate if series.startswith('DEXUS') else rate)
            d.loc[mask,'exchange_rate']=vals
            d.loc[vals.dropna().index,'fx_source']='FRED '+series
        except Exception:print('FRED unavailable',name)
    if d.loc[(d.date>pd.Timestamp('2025-12-01')),'exchange_rate'].isna().any():
        try:
            r=get('https://api.frankfurter.dev/v2/rates',base='USD',quotes='EUR,GBP,MYR,SAR',**{'from':'2026-01-01','to':str(stop.end_time.date())})
            p=Path('out/live_sources');p.mkdir(parents=True,exist_ok=True);(p/'fx_frankfurter.json').write_bytes(r.content)
            d=apply_frankfurter(d,r.json())
        except Exception:print('Frankfurter fallback unavailable')
    return fx_features(d)

def news():
    out=[];coverage={}
    for n in markets:
        try:
            r=get('https://news.google.com/rss/search',q=f'"{n}" (telecom OR smartphone OR 5G OR broadband OR "network equipment" OR "urban digital infrastructure") when:7d',hl='en-US',gl='US',ceid='US:en')
            feed=feedparser.parse(r.content)
            if feed.bozo and not feed.entries:raise ValueError('Invalid RSS')
            for e in feed.entries:
                link=e.get('link','')
                title=e.get('title','')
                if not title or not e.get('published_parsed') or not link.startswith('https://'):continue
                ts=calendar.timegm(e.published_parsed)
                if not 0<=time.time()-ts<=604800:continue
                if any(x['title']==title and x['country']==n for x in out):continue
                out.append(dict(country=n,title=title[:220],link=link,day=datetime.fromtimestamp(ts,timezone.utc).date().isoformat(),source='Google News RSS'))
                if sum(x['country']==n for x in out)>=10:break
            count=sum(x['country']==n for x in out)
            coverage[n]=f'{count} fresh headline(s)' if count else 'No headlines in 7-day window'
        except Exception as e:
            coverage[n]='News source unavailable'
            print('RSS unavailable',n,type(e).__name__)
    return out,coverage

from qwen_local import ask
DOMAIN=re.compile(r"\b(?:telecom(?:munications)?|smartphones?|mobile phones?|cell phones?|handsets?|network (?:equipment|gear)|5g|6g|broadband|fiber|fibre|routers?|cellular|huawei|ericsson|nokia|starlink|satellite internet|urban digital infrastructure)\b",re.I)
TRADE=re.compile(r"\b(?:tariffs?|import (?:ban|bans|restriction|restrictions|duties|duty|curbs?)|export (?:controls?|ban|bans|restriction|restrictions)|customs (?:duties|delays|restrictions)|sanctions?|embargo(?:es)?|supply (?:disruptions?|shortages?|cuts?)|shipment delays?|trade restrictions?)\b",re.I)
RELIEF=re.compile(r"\b(?:refunds?|exemptions?|duty.free|tariff relief|tariff cuts?|tariff reductions?|tariff truce|lift(?:s|ed|ing)? sanctions|reduced tariffs?)\b",re.I)

def label(items):
    for n in markets:
        candidates=[]
        for x in items:
            if x['country']!=n:continue
            # The product-domain gate prevents general trade headlines becoming HS8517 alerts.
            if not DOMAIN.search(x['title']):
                x.update(label='irrelevant',label_reason='Product-domain gate',ai_checked=False)
            else:candidates.append(x)
        for start in range(0,len(candidates),3):
            batch=candidates[start:start+3]
            try:
                a=ask('Qwen2.5-1.5B-Instruct','Classify each numbered headline in order for HS8517 telecom imports. Return {"labels":[...]} with one label per headline: negative-high (explicit adverse import tariff, ban, sanctions or telecom equipment supply disruption); relevant (telecom product, broadband/5G, digital infrastructure or associated demand news); irrelevant (unrelated). A promotion, rollout, financial result or generic political/inflation headline is never negative-high. A tariff on wine, food, gold or other non-telecom goods is irrelevant.',[x['title'] for x in batch])['labels']
                if len(a)!=len(batch):continue
                for x,v in zip(batch,a):
                    if v not in ['negative-high','relevant','irrelevant']:continue
                    x.update(raw_ai_label=v,ai_checked=True,label=v,label_reason='Qwen classification')
                    if v=='negative-high' and (not TRADE.search(x['title']) or RELIEF.search(x['title'])):
                        x.update(label='relevant',label_reason='Risk gate: no explicit adverse trade/supply restriction')
            except Exception as ex:print('No AI classification',n,type(ex).__name__)
