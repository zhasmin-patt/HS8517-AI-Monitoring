"""Part 3 feature engineering and parameter grid adapted from the Part 3 notebook."""
import pandas as pd,numpy as np,lightgbm as lgb
HORIZONS=[1,2,3]
VAL_ORIGINS = pd.to_datetime(["2023-12-01", "2024-03-01", "2024-06-01", "2024-09-01"])
TEST_ORIGINS = pd.to_datetime(["2024-12-01", "2025-03-01", "2025-06-01", "2025-09-01"])

grid = [
    dict(n_estimators=200, learning_rate=0.05, num_leaves=7, min_child_samples=40, subsample=0.8, subsample_freq=1, colsample_bytree=0.8),
    dict(n_estimators=400, learning_rate=0.03, num_leaves=15, min_child_samples=30, subsample=0.8, subsample_freq=1, colsample_bytree=0.8),
    dict(n_estimators=300, learning_rate=0.05, num_leaves=31, min_child_samples=20, subsample=0.8, subsample_freq=1, colsample_bytree=0.8),
    dict(n_estimators=150, learning_rate=0.05, num_leaves=4, min_child_samples=60, subsample=0.8, subsample_freq=1, colsample_bytree=0.8),
]

def features(df):
    df=df.sort_values(["country","date"]).reset_index(drop=True)
    df["y"] = np.log(df["import_value"])
    g = df.groupby("country")["y"]
    feat = df[["country", "date", "y", "import_value", "is_reexport_hub", "income_level"]].copy()
    for k in [0, 1, 2, 3, 6, 12]:
        feat[f"lag{k}"] = g.shift(k)
    feat["mean3"] = g.transform(lambda s: s.rolling(3).mean())
    feat["mean6"] = g.transform(lambda s: s.rolling(6).mean())
    feat["mean12"] = g.transform(lambda s: s.rolling(12).mean())
    feat["std6"] = g.transform(lambda s: s.rolling(6).std())
    feat["std12"] = g.transform(lambda s: s.rolling(12).std())
    feat["mom3"] = feat["mean3"] - g.transform(lambda s: s.shift(3).rolling(3).mean())  # last 3m vs previous 3m
    feat["yoy12"] = feat["mean12"] - g.transform(lambda s: s.shift(12).rolling(12).mean())  # last 12m vs year before
    
    # Annual macro: use the PREVIOUS year's value (what was actually published at forecast time)
    macro_cols = ["gdp_per_capita", "population", "gdp_growth_pct", "inflation_pct",
                  "internet_users_pct", "urban_population_pct", "wgi_pol_stability"]
    annual = df.assign(year=df["date"].dt.year).groupby(["country", "year"])[macro_cols].first().reset_index()
    annual["year"] += 1  # value of year Y becomes available for forecasts made in year Y+1
    annual = annual.rename(columns={c: f"prev_{c}" for c in macro_cols})
    annual["prev_log_gdp_pc"] = np.log(annual.pop("prev_gdp_per_capita"))
    annual["prev_log_pop"] = np.log(annual.pop("prev_population"))
    feat["year"] = feat["date"].dt.year
    feat = feat.merge(annual, on=["country", "year"], how="left")
    
    # Exchange rate: monthly, known at the end of month t
    fx = df[["country", "date", "fx_mom_pct_winsorized", "fx_vol_6m"]]
    feat = feat.merge(fx, on=["country", "date"], how="left")
    feat["income_ord"] = feat["income_level"].map({"Lower middle income": 0, "Upper middle income": 1, "High income": 2})
    
    # Stack horizons: one row per (country, origin t, h)
    rows = []
    ylook = df.set_index(["country", "date"])["y"]
    for h in HORIZONS:
        r = feat.copy()
        r["h"] = h
        r["target_date"] = r["date"] + pd.DateOffset(months=h)
        r["target_month"] = r["target_date"].dt.month
        # seasonal anchor: same target month one year earlier, relative to current level (known at t since h <= 12)
        sa = pd.MultiIndex.from_arrays([r["country"], r["target_date"] - pd.DateOffset(months=12)])
        r["seasonal_anchor"] = ylook.reindex(sa).values - r["mean3"]
        r["y_target"] = ylook.reindex(pd.MultiIndex.from_arrays([r["country"], r["target_date"]])).values
        rows.append(r)
    panel = pd.concat(rows, ignore_index=True)
    panel["target"] = panel["y_target"] - panel["mean3"]
    panel = panel[panel["lag12"].notna()]  # needs 12 months of history → origins from Jan 2022
    
    FEATURES = ["h", "target_month", "seasonal_anchor",
                "lag0", "lag1", "lag2", "lag3", "lag6", "lag12",
                "mean3", "mean6", "mean12", "std6", "std12", "mom3", "yoy12",
                "prev_log_gdp_pc", "prev_log_pop", "prev_gdp_growth_pct", "prev_inflation_pct",
                "prev_internet_users_pct", "prev_urban_population_pct", "prev_wgi_pol_stability",
                "fx_mom_pct_winsorized", "fx_vol_6m", "income_ord", "is_reexport_hub"]
    # level features are expressed relative to the current 3-month level, so the model learns dynamics, not size
    for c in ["lag0", "lag1", "lag2", "lag3", "lag6", "lag12", "mean6", "mean12"]:
        panel[c] = panel[c] - panel["mean3"]
    panel["mean3_level"] = panel["mean3"]  # keep the size of the market as its own feature
    FEATURES = [f if f != "mean3" else "mean3_level" for f in FEATURES]
    print("Model rows:", len(panel), "| features:", len(FEATURES))
    return panel,FEATURES

def forecast(data,t,k):
    panel,cols=data
    t=pd.Timestamp(t)
    train=panel[(panel.target_date<=t)&panel.target.notna()]
    z=panel[panel.date==t].copy()
    m=lgb.LGBMRegressor(random_state=42,verbose=-1,n_jobs=2,**grid[k]).fit(train[cols],train.target)
    z['forecast']=np.exp(m.predict(z[cols])+z.mean3_level)
    z['actual']=np.exp(z.y_target)
    z['naive']=z.import_value
    return z[['country','date','target_date','h','forecast','actual','naive']]

def wape(z,col='forecast'):
    return 100*(z.actual-z[col]).abs().sum()/z.actual.sum()
def evaluate(data):
    val=[wape(pd.concat([forecast(data,t,k) for t in VAL_ORIGINS])) for k in range(4)]
    k=int(np.argmin(val))
    z=pd.concat([forecast(data,t,k) for t in TEST_ORIGINS])
    print(val,k,wape(z),wape(z,'naive'))
    z.to_csv('backtest.csv',index=False)
    return k
if __name__=='__main__':
    d=pd.read_csv('history.csv')
    d['date']=pd.to_datetime(d.month)
    x=features(d)
    k=evaluate(x)
    forecast(x,'2025-12-01',k).to_csv('baseline.csv',index=False)
