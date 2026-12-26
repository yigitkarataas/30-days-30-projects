"""Time-ordered backtest of simple demand forecasting baselines."""
import json
import math
import sys


def backtest(values, window=3):
    if window < 2 or len(values) <= window or not all(math.isfinite(x) for x in values):
        raise ValueError('need finite observations and a valid training window')
    forecasts = {'last_value':[], 'moving_average':[]}
    actuals = values[window:]
    for i in range(window,len(values)):
        forecasts['last_value'].append(values[i-1])
        forecasts['moving_average'].append(sum(values[i-window:i])/window)
    denominator = sum(abs(x) for x in actuals)
    metrics = {}
    for name, predicted in forecasts.items():
        errors = [abs(a-p) for a,p in zip(actuals,predicted)]
        metrics[name] = {'mae':sum(errors)/len(errors), 'wape':sum(errors)/denominator if denominator else None,
                         'forecasts':predicted}
    return {'actuals':actuals, 'metrics':metrics, 'best_mae':min(metrics,key=lambda k:(metrics[k]['mae'],k))}


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.dumps(backtest(**json.load(f)), indent=2))
