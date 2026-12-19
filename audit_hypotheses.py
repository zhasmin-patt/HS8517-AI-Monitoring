"""Independently verify H3 and H6 from the submitted 55-country panel."""
import pandas as pd
from scipy.stats import spearmanr
from pathlib import Path

def main():
    d=pd.read_csv("history.csv")
    y=d[d.month.str.startswith("2025")].groupby("country").agg(imports=("import_value","sum"),population=("population","first"))
    x=d[d.month.str.startswith("2024")].groupby("country").agg(internet=("internet_users_pct","first"),urban=("urban_population_pct","first"))
    z=y.join(x);z["imports_pc"]=z.imports/z.population
    # Four raw p-values and correlations are from the submitted Part 2 CSV.
    rows=[("H1","GDP per capita / market size",55,.28614718614718604,.03418461951175056),
          ("H2","Initial market size / CAGR",55,.07453102453102452,.5886494095735699),
          ("H4","Inflation / volatility",54,-.13283781208309509,.33828155637154156),
          ("H5","Political stability / volatility",55,.04978354978354983,.7181380013541729)]
    for h,v in [("H3","internet"),("H6","urban")]:
        j=z[["imports_pc",v]].dropna()
        r,p=spearmanr(j.imports_pc,j[v])
        rows.append((h,("Internet penetration" if v=="internet" else "Urbanisation")+" / imports per capita",len(j),r,p))
    t=pd.DataFrame(rows,columns=["hypothesis","variable_pair","n","rho","p_raw"]).sort_values("p_raw")
    t["p_holm"]=(t.p_raw*(len(t)-pd.Series(range(len(t)),index=t.index))).cummax().clip(upper=1)
    t["result"]=t.p_holm.lt(.05).map({True:"Supported",False:"Not supported"})
    t["basis"]="Part 2 reported raw values"
    t.loc[t.hypothesis.isin(["H3","H6"]),"basis"]="Recomputed from 55-country panel"
    t.sort_values("hypothesis").to_csv("Hypotheses_Verified.csv",index=False)
    print(t.to_string(index=False))
if __name__=="__main__":main()
