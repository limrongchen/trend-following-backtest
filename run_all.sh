#!/usr/bin/env bash
# rebuild every table and chart in this repo, in order. stops at the first error.
# run from the project folder: bash run_all.sh   (add --download to download prices first)
set -e

if [ "$1" == "--download" ]; then
    python3 data/download.py
    python3 data/download_long.py
    python3 data/download_french.py
fi

echo "== tests =="
python3 -m pytest tests -q

echo "== benchmarks =="
python3 backtest/run_benchmark.py

echo "== strategy 1: dual momentum (1A and 1B) =="
python3 strategies/dual_momentum/param_search.py
python3 strategies/dual_momentum/run_test.py
python3 strategies/dual_momentum/risk_train_check.py
python3 strategies/dual_momentum/risk_test.py
python3 strategies/dual_momentum/long_history.py
python3 strategies/dual_momentum/beta_train_search.py
python3 strategies/dual_momentum/century_check.py

echo "== strategy 2: MA filter =="
python3 strategies/ma_filter/ma_search.py
python3 strategies/ma_filter/run_ma_test.py

echo "== strategy 3: sector rotation =="
python3 strategies/sector_rotation/v1_sectors_only/train_search.py
python3 strategies/sector_rotation/v1_sectors_only/run_test.py
python3 strategies/sector_rotation/v1_sectors_only/why_it_failed.py
python3 strategies/sector_rotation/v2_sectors_hedge/train_search.py
python3 strategies/sector_rotation/v2_sectors_hedge/filter_check.py
python3 strategies/sector_rotation/v2_sectors_hedge/run_test.py
python3 strategies/sector_rotation/v2_sectors_hedge/compare_report.py

echo "== strategy 4: core + satellite =="
python3 strategies/core_satellite/optimize_core.py
python3 strategies/core_satellite/run_test.py
python3 strategies/core_satellite/smart_core_check.py
python3 strategies/core_satellite/fine_grid_check.py

echo "== strategy 5: 60/40 with a momentum hedge =="
python3 strategies/hedged_60_40/train_search.py
python3 strategies/hedged_60_40/run_periods.py

echo "== strategy 6: 60/40 hedge + volatility scaling =="
python3 strategies/vol_scaled_60_40/train_search.py
python3 strategies/vol_scaled_60_40/run_test.py

echo "== strategy 7: stock momentum long/short =="
python3 strategies/stock_momentum/long_short.py

echo "== dropped: DAA =="
python3 strategies/daa/train_search.py
python3 strategies/daa/run_test.py
python3 strategies/daa/canary_search.py
python3 strategies/daa/run_canary_test.py
python3 strategies/daa/why_hiding.py
python3 strategies/daa/component_test.py

echo "== reports =="
python3 reports/check_years.py
python3 reports/plot_results.py
python3 reports/strategy_summary.py
python3 reports/headline.py
python3 reports/bootstrap.py
python3 reports/hedges.py

echo "== proof checks: same assets in every period, luck test, checks/ pages =="
python3 reports/proof_checks.py
python3 reports/write_checks.py

echo "done: every table and chart rebuilt"
