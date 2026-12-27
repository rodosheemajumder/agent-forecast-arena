from app.stats import brier, interval

def test_brier():
    assert brier([1, 0], [True, False]) == 0

def test_interval():
    assert interval([0.5, 0.5], 100) == [0.5, 0.5]