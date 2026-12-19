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
        a=[dict(country='USA',title='Test only')]
        with patch('sources.ask',return_value={'labels':['negative-high']}):label(a)
        self.assertEqual(a[0]['label'],'negative-high')
    def test_failure(self):
        a=[dict(country='USA',title='Test only')]
        with patch('sources.ask',side_effect=TimeoutError):label(a)
        self.assertNotIn('label',a[0])
    def test_qwen_review_guardrail(self):
        d=[dict(country="United Kingdom",alerts="Negative outlook"),dict(country="Germany",alerts="Within rules")]
        with patch("monitor.ask",return_value={"actions":["review_stock_plan"]}):
            note=qwen_review(d,[])
            self.assertIn("1 of 2",note)
            self.assertIn("United Kingdom",note)
            self.assertNotIn("Germany",note)
        with patch("monitor.ask",return_value={"actions":["check_trade_rules"]}):
            self.assertRaises(ValueError,qwen_review,d,[])
if __name__=='__main__':unittest.main()
