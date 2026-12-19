"""Recreate the connected-source audit without new external data requests."""
import os,json,shutil,tempfile
from pathlib import Path
from unittest.mock import patch
import pandas as pd
import monitor
from sources import markets,trade_rows,apply_frankfurter,fx_features
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'out'/'connected_audit'
def main():
    with tempfile.TemporaryDirectory(prefix='hs8517_audit_') as tmp:
        w=Path(tmp)
        for f in ['snapshot.csv.gz','history.csv.gz','backtest.csv','baseline.csv','Q1_check.csv','Q1_detail.csv','prepare_data.py']:
            shutil.copy2(ROOT/f,w/f)
        shutil.copytree(ROOT/'vintages',w/'vintages')
        import gzip
        for f in ['snapshot','history']:
            with gzip.open(w/(f+'.csv.gz'),'rb') as src,(w/(f+'.csv')).open('wb') as dst:shutil.copyfileobj(src,dst)
        d=pd.read_csv(w/'snapshot.csv');d['date']=pd.to_datetime(d.month)
        for file in sorted((SOURCE/'raw').glob('*.json')):
            if file.name=='fx_frankfurter.json':continue
            row,=json.loads(file.read_text())['data']
            n=next(n for n,c in markets.items() if c==row['reporterCode'])
            s=str(row['period']);m=pd.Period(s[:4]+'-'+s[4:],freq='M')
            assert len(trade_rows([row],n,m))==1
            hist=d[d.country==n].sort_values('date').iloc[-1]
            x=hist[['country','country_code','iso3','income_level','is_reexport_hub']].to_dict()
            x.update(date=m.to_timestamp(),month=str(m),import_value=float(row['primaryValue']),exchange_rate=1 if n=='USA' else None,fx_source='USD reference' if n=='USA' else 'Unavailable')
            d=pd.concat([d,pd.DataFrame([x])],ignore_index=True)
        d=fx_features(apply_frankfurter(d,json.loads((SOURCE/'raw'/'fx_frankfurter.json').read_text())))
        monitor.check(d)
        assert len(d)==3341
        assert d[d.month>'2025-12'].exchange_rate.notna().all()
        d.to_csv(w/'live.csv',index=False)
        items=[{k:x[k] for k in ('country','title','link','day','source')} for x in json.loads((SOURCE/'news.json').read_text())]
        coverage={n:f'{sum(x["country"]==n for x in items)} recent RSS headline(s) archived on 2026-12-19' for n in markets}
        old=Path.cwd()
        try:
            os.chdir(w)
            with patch('monitor.update',side_effect=lambda z:z),patch('monitor.news',return_value=(items,coverage)):
                monitor.run('monthly',True)
        finally:os.chdir(old)
        dest=ROOT/'out'/'connected_replay';dest.mkdir(parents=True,exist_ok=True)
        shutil.copytree(w/'out'/'monthly',dest,dirs_exist_ok=True)
        print('Recreated report:',dest/'Market_Monitor.html')
if __name__=='__main__':main()
