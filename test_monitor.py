import unittest
from unittest.mock import patch
from monitor import *
class MonitorTest(unittest.TestCase):
    def test_thresholds(self):
        self.assertFalse(rules(10,10,0,-10,5,False))
        self.assertEqual(len(rules(-11,10,-1,-11,-6,True)),5)
        self.assertEqual(len(rules(11,10,2,None,None,False)),1)
    def test_data_quality(self):
        d=pd.read_csv('history.csv')
        d['date']=pd.to_datetime(d.month)
        check(d)
        self.assertRaises(ValueError,check,pd.concat([d,d.head(1)]))
        self.assertRaises(ValueError,check,d.drop(d[d.country=='USA'].index[3]))
    def test_backtest(self):
        z=pd.read_csv('backtest.csv')
        self.assertEqual(len(z),660)
        self.assertTrue((z.date<z.target_date).all())
        self.assertAlmostEqual(wape(z),12.65,places=2)
        self.assertLess(wape(z),wape(z,'naive'))
    def test_label(self):
        a=[dict(country='USA',title='US announces import ban on telecom equipment')]
        with patch('sources.ask',return_value={'labels':['negative-high']}):label(a)
        self.assertEqual(a[0]['label'],'negative-high')
    def test_failure(self):
        a=[dict(country='USA',title='US announces import ban on telecom equipment')]
        with patch('sources.ask',side_effect=TimeoutError):label(a)
        self.assertNotIn('label',a[0])
    def test_news_gates(self):
        a=[dict(country="USA",title="Tariff refunds on wine"),dict(country="USA",title="Free Samsung smartphone promotion"),dict(country="USA",title="US import ban on telecom network equipment")]
        with patch("sources.ask",return_value={"labels":["negative-high","negative-high"]}):label(a)
        self.assertEqual([x["label"] for x in a],["irrelevant","relevant","negative-high"])
        self.assertFalse(a[0]["ai_checked"])
    def test_qwen_review_guardrail(self):
        d=[dict(country="United Kingdom",alerts="Negative outlook"),dict(country="Germany",alerts="Within rules")]
        with patch("monitor.ask",return_value={"actions":["review_stock_plan"]}):
            note=qwen_review(d,[])
            self.assertIn("1 of 2",note)
            self.assertIn("United Kingdom",note)
            self.assertNotIn("Germany",note)
        with patch("monitor.ask",return_value={"actions":["check_trade_rules"]}):
            self.assertRaises(ValueError,qwen_review,d,[])
    def test_q1_trade_and_fx(self):
        import json
        from sources import trade_rows
        q=pd.read_csv("Q1_detail.csv")
        self.assertEqual(len(q),15)
        self.assertAlmostEqual(wape(q),7.70,places=2)
        for p in Path("raw").glob("*.json"):
            row=json.loads(p.read_text())["data"][0]
            name=next(k for k,v in markets.items() if v==row["reporterCode"])
            month=pd.Period(str(row["period"])[:4]+"-"+str(row["period"])[4:],freq="M")
            self.assertEqual(len(trade_rows([row],name,month)),1)
            self.assertEqual(trade_rows([dict(row,partner2Code=999)],name,month),[])
        d=pd.read_csv("snapshot.csv")
        z=d[d.month.str.startswith("2026")]
        self.assertEqual(len(z),15)
        self.assertEqual(z.exchange_rate.notna().sum(),15)
        self.assertTrue((z.exchange_rate>0).all())
    def test_hypotheses_final(self):
        from audit_hypotheses import main
        main()
        h=pd.read_csv("Hypotheses_Verified.csv").set_index("hypothesis")
        self.assertEqual(set(h[h.result=="Supported"].index),{"H3","H6"})
        self.assertAlmostEqual(h.loc["H6","rho"],.36385,places=5)
        self.assertAlmostEqual(h.loc["H6","p_holm"],.03160,places=5)
    def test_qwen_init_fallback(self):
        with patch('qwen_local.load_model',side_effect=RuntimeError('no model')):
            self.assertFalse(enable_ai(True))
        with patch('qwen_local.load_model') as load:
            self.assertFalse(enable_ai(False))
            load.assert_not_called()
            self.assertTrue(enable_ai(True))
    def test_schedule_initialization(self):
        from scheduled import select_mode
        self.assertEqual(select_mode(19,False),'monthly')
        self.assertEqual(select_mode(3,True),'monthly')
        self.assertEqual(select_mode(19,True),'weekly')
if __name__=='__main__':unittest.main()
