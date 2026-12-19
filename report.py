from html import escape as esc
from datetime import datetime,timezone
from email.message import EmailMessage
def pct(v):
    return 'Unavailable' if v is None else f'{v:+.1f}%'
def money(x):return f'${x/1e9:.2f}bn'
def line(r):
    high=max(r['history']+r['future']+r['old'])*1.1
    def path(a,start,color,dash=''):
        pts=' '.join(f'{12+(i+start)*29},{132-122*v/high:.1f}' for i,v in enumerate(a))
        return f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}"/>'
    return '<svg viewBox="0 0 430 155" width="100%" aria-label="12 monthly imports and forecasts, followed by 3 forecasts"><rect x="344" y="0" width="85" height="132" fill="#e1f2ed"/><path d="M12 132 H427" stroke="#ced8df"/>'+path(r['old'],0,'#a0acb9','5 4')+path(r['history'],0,'#143758')+path([r['history'][-1]]+r['future'],11,'#008577')+'<text x="10" y="149">12 months</text><text x="300" y="149">Latest</text><text x="396" y="149">+3</text></svg>'
def render(folder,mode,rows,news,summary):
    now=datetime.now(timezone.utc).strftime('%d %b %Y %H:%M UTC')
    total=sum(x['alerts']!='Within rules' for x in rows)
    flagged=[r for r in rows if r['alerts']!='Within rules']
    title=f"{total} of 5 markets need review." + (' '+', '.join(r['country'] for r in flagged)+'.' if flagged else ' No alerts in available data.')

    body="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>HS 8517 | Market monitor</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f4f6f8;color:#15334c;font:15px/1.5 Arial,sans-serif;font-variant-numeric:tabular-nums}main{max-width:1240px;margin:auto;padding:30px}header{background:#102f49;color:white;padding:28px 34px;border-radius:16px}h1{font-size:clamp(23px,3vw,35px);line-height:1.15;margin:16px 0}small,footer{color:#53687a}header small{color:#bbe0dd}button{cursor:pointer;border:1px solid #bccad3;background:white;border-radius:6px;padding:9px 14px;color:#183b57}button[aria-pressed=true]{background:#15334c;color:white}nav{display:flex;gap:8px;flex-wrap:wrap;margin:24px 0 12px}article{padding:22px;background:white;border:1px solid #dbe3e9;margin-bottom:12px;border-radius:12px;display:grid;grid-template-columns:1fr 1.4fr 1fr;gap:22px;align-items:center}h2,h3,p{margin:5px 0 10px}strong{font-size:26px}.alert{color:#ac390f}.ok{color:#087466}section{padding:18px 0}svg text{fill:#52697c;font-size:13px}details{grid-column:1/-1;border-top:1px solid #e4eaef;padding-top:9px}summary{cursor:pointer}a{color:#086562}article[hidden]{display:none}footer{font-size:13px} @media(max-width:760px){main{padding:12px}article{grid-template-columns:1fr;gap:6px}header{padding:20px}}@media print{nav{display:none}article{break-inside:avoid}body{background:white}}</style><main>"""
    body+=f'<header><small>HS 8517 &nbsp; / &nbsp; TELECOM IMPORTS &nbsp; / &nbsp; {mode.upper()}</small><h1>{title}</h1><small>Built {now} &nbsp; • &nbsp; Latest available trade month shown by country; news window is separate. Check reporting delays before acting.</small></header>'
    body+='<section><b>'+('Qwen-assisted review draft' if summary else 'Rule-based review · AI summary unavailable')+'</b><p>'+esc(summary or 'Verify shipment timing and local sales before changing stock. A gap can reflect a forecast error or a change in trade flows.')+'</p></section>'
    if mode=='snapshot':
        import csv
        body+='<details open><summary><b>Q1 2026 check against the original December forecast</b></summary><p>Across 15 observations the weighted absolute percentage error was 7.70%. Malaysia finished just 2.8% below forecast, yet January alone was 27.5% below it. Verify shipment timing before revising orders.</p><div style="overflow:auto"><table style="width:100%;text-align:right;white-space:nowrap"><tr><th style="text-align:left">Market</th><th>Forecast</th><th>Actual</th><th>Gap</th><th>Monthly WAPE</th></tr>'
        for x in csv.DictReader(open('Q1_check.csv')):
            body+=f"""<tr><td style="text-align:left">{x['country']}</td><td>{money(float(x['forecast']))}</td><td>{money(float(x['actual']))}</td><td>{pct(float(x['gap_pct']))}</td><td>{float(x['monthly_WAPE']):.1f}%</td></tr>"""
        body+='</table></div></details><h2 style="margin-top:28px">March 2026 review and April–June outlook</h2><p>Historical replay. March comparisons below use February forecasts. FX uses archived daily USD reference rates. Historical replay does not include live news. Check timestamps and sources before acting.</p>'
    body+='<nav><button aria-pressed=true onclick="filterRows(this,false)">All markets</button><button onclick="filterRows(this,true)">Review only</button><button onclick="window.print()">Print</button></nav><p>Monthly imports in USD. Navy shows actuals, grey shows earlier forecasts and teal shows the next three months. Each chart starts at zero with its own scale.</p>'
    for r in rows:
        n=r['country']
        s=r['alerts']
        status='ok' if s=='Within rules' else 'alert'
        body+=f"""<article class="{status}-row"><div><small>{r['month']} &nbsp; / &nbsp; HS 8517</small><h2>{n}</h2><strong>{money(r['actual'])}</strong><p>{pct(r['gap'])} vs {money(r['expected'])} forecast</p><b class="{status}">{s if status=='alert' else 'No alerts in available data'}</b></div>
        <div>{line(r)}</div><div><small>Next three months</small><h2>{money(r['next3'])} &nbsp; {pct(r['growth'])} YoY</h2>Actual MoM &nbsp; {pct(r['mom'])}<br>Actual YoY &nbsp; {pct(r['yoy'])}<br>FX MoM &nbsp; {pct(r['fx'])}<br><small>{esc(str(r.get('fx_source','Unavailable')))}</small><br>2025 WAPE &nbsp; {r['wape']:.2f}%</div>
        <details><summary>Forecast details and news</summary><p><b>News coverage:</b> {esc(r.get('news_coverage','Unavailable'))}</p><p>Comparison forecast origin {r['origin']}. Next three months in order &nbsp; {' / '.join(map(money,r['future']))}. Change in projected growth &nbsp; {str(r['change_pp'])+' pp' if r['change_pp'] is not None else 'unavailable'}.</p>"""
        body+=''.join(f'<p>{esc(x["day"])} · {esc(x.get("label","unclassified"))} · {esc(x.get("label_reason","Unassessed"))} · <a rel="noreferrer" href="{esc(x["link"])}">{esc(x["title"])}</a></p>' for x in news if x['country']==n) or 'No headline evidence in this run; this does not establish absence of risk.'
        body+='</details></article>'
    body+='''<footer><h3>How to read the monitor</h3>UN Comtrade, imports from World in current USD. Monthly and annual changes compare the latest value to one and twelve months earlier. The gap is actual divided by forecast minus one. Review thresholds use 2025 absolute errors summed and divided by total actuals (WAPE), a screening rule. Forecast growth compares the next three months with the same period a year earlier. Review negative growth, declines over 10 percentage points, FX moves over 5% or adverse high-impact headlines. FX uses local currency per USD. US dollar reference stays at 1. New observations use FRED or Frankfurter daily mean, as indicated. Comtrade preview records are published aggregates, subject to revision. The model uses the team’s historical macro data. Imports include network equipment and parts and may differ from retail sales.</footer></main>
<script>function filterRows(b,only){document.querySelectorAll('article').forEach(x=>x.hidden=only&&x.classList.contains('ok-row'));document.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b))}</script></html>'''
    (folder/'Market_Monitor.html').write_text(body,encoding='utf8')
    msg=EmailMessage()
    msg['Subject']='HS 8517 / '+mode+' / '+title
    msg.set_content(title+'\n'+(summary or 'Review the attached dashboard.')+'\n'+'\n'.join(x['country']+' '+x['month']+' '+x['alerts'] for x in rows))
    msg.add_attachment(body.encode(),maintype='text',subtype='html',filename='Market_Monitor.html')
    (folder/'Review.eml').write_bytes(msg.as_bytes())
