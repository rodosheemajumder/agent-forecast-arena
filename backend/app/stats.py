import numpy as np

def brier(probs, outcomes):
    return float(np.mean((np.array(probs) - np.array(outcomes, float)) ** 2))

def numpy_boot(d, n):
    rng = np.random.default_rng(42)
    d = np.array(d)
    return np.concatenate([d[rng.integers(0, len(d), (min(100, n - i), len(d)))].mean(1)
                           for i in range(0, n, 100)])

try:
    from fastboot import bootstrap
except ImportError:
    bootstrap = numpy_boot

def interval(diffs, n=1000):
    return np.percentile(bootstrap(diffs, n), [2.5, 97.5]).tolist()