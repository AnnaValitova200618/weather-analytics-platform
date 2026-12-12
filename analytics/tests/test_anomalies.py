import sys
import unittest
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from anomalies import detect_anomalies, evaluate

class DetectionTests(unittest.TestCase):
    def sample(self):
        return pd.DataFrame(dict(station_id=[1]*100,
            timestamp=pd.date_range('2026-01-01', periods=100, freq='min'),
            temperature=[10.]*99+[100.], humidity=[50.]*100,
            pressure=[1013.]*100, wind_speed=[2.]*100, is_anomaly=[0]*99+[1]))
    def test_independent_labels_and_time(self):
        data=self.sample()
        result=detect_anomalies(data)
        self.assertTrue(result.iloc[-1].detected)
        self.assertTrue((result.timestamp > result.baseline_end).all())
        data['is_anomaly']=1-data.is_anomaly
        pd.testing.assert_series_equal(result.score,detect_anomalies(data).score)
        self.assertEqual(evaluate(result)['tp'],1)
    def test_insufficient_history(self):
        self.assertTrue(detect_anomalies(self.sample().head(10)).empty)
    def test_constant_signal(self):
        data=self.sample(); data['temperature']=10.
        result=detect_anomalies(data)
        self.assertFalse(result.detected.any())
        self.assertIsNone(evaluate(result)['precision'])
if __name__ == '__main__': unittest.main()
