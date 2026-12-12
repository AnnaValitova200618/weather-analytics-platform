"""Independent per-station detection using an earlier temporal baseline."""
import numpy as np
import pandas as pd

METRICS = ['temperature', 'humidity', 'pressure', 'wind_speed']

def detect_anomalies(frame, min_baseline=30, threshold=3.5):
    outputs = []
    for station, group in frame.groupby('station_id'):
        group = group.sort_values('timestamp').copy()
        times = group['timestamp'].drop_duplicates().sort_values()
        if len(times) < 2:
            continue
        cutoff = times.iloc[min(int(len(times) * .7), len(times) - 1)]
        train = group[group.timestamp < cutoff]
        test = group[group.timestamp >= cutoff].copy()
        if len(train) < min_baseline or test.empty:
            continue
        baseline = train[METRICS].astype(float).copy()
        values = test[METRICS].astype(float).copy()
        baseline['wind_speed'] = np.log1p(baseline['wind_speed'].clip(lower=0))
        values['wind_speed'] = np.log1p(values['wind_speed'].clip(lower=0))
        median = baseline.median()
        # Floors prevent division by zero for constant or rounded signals.
        floor = pd.Series([.5, 1., .5, .1], index=METRICS)
        scale = (baseline.sub(median).abs().median() * 1.4826).clip(lower=floor)
        scores = values.sub(median).abs().div(scale)
        test['score'] = scores.max(axis=1)
        test['detected'] = test['score'] >= threshold
        test['dominant_metric'] = scores.idxmax(axis=1)
        test['baseline_count'] = len(train)
        test['baseline_end'] = train.timestamp.max()
        outputs.append(test)
    return pd.concat(outputs, ignore_index=True) if outputs else pd.DataFrame()

def evaluate(scored):
    actual = scored['is_anomaly'].astype(bool)
    predicted = scored['detected'].astype(bool)
    tp = int((actual & predicted).sum())
    fp = int((~actual & predicted).sum())
    fn = int((actual & ~predicted).sum())
    tn = int((~actual & ~predicted).sum())
    return dict(tp=tp, fp=fp, fn=fn, tn=tn,
                precision=tp/(tp+fp) if tp+fp else None,
                recall=tp/(tp+fn) if tp+fn else None)
