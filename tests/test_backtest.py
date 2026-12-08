# small tests for the parts every strategy depends on. made-up prices, so the right answer is known.
# run: python3 -m pytest tests
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from engine import run_backtest
from metrics import cagr, max_drawdown, sharpe
from trade_dates import to_trade_dates
from strategies.dual_momentum.dual_momentum import dual_momentum_weights, blended_momentum


def fake_prices(days=600, seed=0):
    dates = pd.bdate_range("2010-01-01", periods=days)
    rng = np.random.default_rng(seed)
    r = rng.normal(0.0003, 0.01, size=(days, 4))
    p = pd.DataFrame(100 * np.cumprod(1 + r, axis=0), index=dates, columns=["A", "B", "C", "BIL"])
    p["BIL"] = 100 * (1.0001 ** np.arange(days))       # cash goes up slowly and smoothly
    return p


# ---- engine ----

def test_buy_and_hold_matches_the_price():
    p = fake_prices()
    w = pd.DataFrame({"A": [1.0]}, index=[p.index[0]])
    eq = run_backtest(p[["A"]], w)
    assert np.allclose(eq.values, (p["A"] / p["A"].iloc[0] * 100).values)


def test_cost_is_charged_on_what_is_traded():
    # day 0: all in A. day 1: switch everything to B. turnover = 2 x value, so cost = 2 x value x cost
    p = pd.DataFrame({"A": [100.0, 100.0, 100.0], "B": [50.0, 50.0, 50.0]},
                     index=pd.bdate_range("2020-01-01", periods=3))
    w = pd.DataFrame({"A": [1.0, 0.0], "B": [0.0, 1.0]}, index=p.index[:2])
    eq = run_backtest(p, w, cost=0.001)
    assert eq.iloc[0] == pytest.approx(100.0)          # first buy is free (nothing to sell)
    assert eq.iloc[1] == pytest.approx(100.0 - 200.0 * 0.001)


def test_no_cost_means_no_change_when_prices_are_flat():
    p = pd.DataFrame({"A": [10.0] * 5, "B": [20.0] * 5}, index=pd.bdate_range("2020-01-01", periods=5))
    w = pd.DataFrame({"A": [1.0, 0.0, 0.5], "B": [0.0, 1.0, 0.5]}, index=p.index[[0, 2, 4]])
    assert np.allclose(run_backtest(p, w).values, 100.0)


# ---- no look-ahead ----

def test_signal_is_traded_next_month():
    month_end = pd.DatetimeIndex(["2020-01-31", "2020-02-29"])
    w = pd.DataFrame({"A": [1.0, 1.0]}, index=month_end)
    month_starts = pd.DatetimeIndex(["2020-02-03", "2020-03-02", "2020-04-01"])
    out = to_trade_dates(w, month_starts)
    assert list(out.index) == list(pd.DatetimeIndex(["2020-02-03", "2020-03-02"]))


def test_future_prices_dont_change_todays_weights():
    p = fake_prices()
    cut = p.index[400]
    w_all = dual_momentum_weights(blended_momentum(p, (3, 6)), top_n=2)
    future_changed = p.copy()
    future_changed.loc[future_changed.index > cut] *= 3      # wreck everything after the cut
    w_changed = dual_momentum_weights(blended_momentum(future_changed, (3, 6)), top_n=2)
    before = w_all.index[w_all.index < cut - pd.offsets.MonthEnd(1)]
    pd.testing.assert_frame_equal(w_all.loc[before], w_changed.loc[before])


# ---- strategy weights ----

def test_weights_add_up_to_one():
    p = fake_prices()
    w = dual_momentum_weights(blended_momentum(p, (3, 6)), top_n=2)
    w = w[w.sum(axis=1) > 0]
    assert np.allclose(w.sum(axis=1), 1.0)
    assert (w >= 0).all().all()


def test_weak_assets_go_to_cash():
    # everything falls hard, so nothing beats cash and it should be 100% BIL
    dates = pd.bdate_range("2010-01-01", periods=400)
    p = pd.DataFrame({"A": np.linspace(100, 40, 400), "B": np.linspace(100, 50, 400),
                      "BIL": np.linspace(100, 101, 400)}, index=dates)
    w = dual_momentum_weights(blended_momentum(p, (3,)), top_n=2)
    w = w[w.sum(axis=1) > 0]
    assert np.allclose(w["BIL"], 1.0)


# ---- metrics ----

def test_max_drawdown():
    eq = pd.Series([100, 120, 90, 130, 65, 140])
    assert max_drawdown(eq) == pytest.approx(65 / 130 - 1)


def test_cagr_doubling_in_one_year():
    eq = pd.Series(np.linspace(100, 200, 253))      # 252 daily steps = 1 year
    assert cagr(eq) == pytest.approx(2 ** (252 / 253) - 1, rel=1e-6)


def test_sharpe_of_returns_equal_to_cash_is_zero():
    r = pd.Series(np.random.default_rng(1).normal(0.001, 0.01, 500))
    assert sharpe(r - r.mean(), None) == pytest.approx(0.0, abs=1e-12)
