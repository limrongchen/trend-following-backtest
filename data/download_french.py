# download Ken French's 10 industry portfolios and the market factors (monthly, from 1926)
# run from the project folder: python3 data/download_french.py
# if the download is blocked (for example an SSL error on a school network or VPN), download the two zip
# files in a browser, put them in the data/ folder, and run this again. it reads local zips first:
#   https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/10_Industry_Portfolios_CSV.zip
#   https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip
#   https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/10_Portfolios_Prior_12_2_CSV.zip
#   https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/10_Industry_Portfolios_daily_CSV.zip
import io
import sys
import zipfile
import urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))
from config import FRENCH_INDUSTRY_FILE, FRENCH_FACTORS_FILE, FRENCH_MOM_FILE, FRENCH_INDUSTRY_DAILY_FILE, DATA_END

BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"


def read_monthly(zip_name):
    local = ROOT / "data" / zip_name
    if local.exists():
        raw = local.read_bytes()
        print(f"reading {local.name} from the data folder")
    else:
        raw = urllib.request.urlopen(BASE + zip_name, timeout=60).read()
    z = zipfile.ZipFile(io.BytesIO(raw))
    lines = z.open(z.namelist()[0]).read().decode("latin-1").splitlines()
    # the first table is monthly: its header line starts with a comma, and it ends at the first blank line
    start = next(i for i, l in enumerate(lines) if l.strip().startswith(","))
    rows = []
    for l in lines[start + 1:]:
        if not l.strip():
            break
        rows.append(l)
    header = [h.strip() for h in lines[start].split(",")]
    df = pd.read_csv(io.StringIO("\n".join(rows)), header=None, names=["Date"] + header[1:])
    dates = df["Date"].astype(str).str.strip()
    if dates.str.len().iloc[0] == 8:                           # daily file: YYYYMMDD
        df["Date"] = pd.to_datetime(dates, format="%Y%m%d")
    else:                                                      # monthly file: YYYYMM
        df["Date"] = pd.to_datetime(dates, format="%Y%m") + pd.offsets.MonthEnd(0)
    df = df.set_index("Date").astype(float) / 100        # French gives returns in percent
    return df.loc[:DATA_END]


ind = read_monthly("10_Industry_Portfolios_CSV.zip")
ff = read_monthly("F-F_Research_Data_Factors_CSV.zip")
ind.to_csv(ROOT / FRENCH_INDUSTRY_FILE)
ff.to_csv(ROOT / FRENCH_FACTORS_FILE)
print(f"industries: {list(ind.columns)}, {ind.index[0].date()} to {ind.index[-1].date()}")
print(f"factors: {list(ff.columns)}, {ff.index[0].date()} to {ff.index[-1].date()}")
print(f"Saved {FRENCH_INDUSTRY_FILE} and {FRENCH_FACTORS_FILE}")

# 10 portfolios sorted on prior 2-12 month return (the first table is value-weighted, monthly)
mom = read_monthly("10_Portfolios_Prior_12_2_CSV.zip")
mom.to_csv(ROOT / FRENCH_MOM_FILE)
print(f"momentum deciles: {list(mom.columns)}, {mom.index[0].date()} to {mom.index[-1].date()}")
print(f"Saved {FRENCH_MOM_FILE}")

# 10 industries, DAILY (for volatility in the 1B check and the sector stand-ins for 1992-2008)
daily = read_monthly("10_Industry_Portfolios_daily_CSV.zip")
daily.to_csv(ROOT / FRENCH_INDUSTRY_DAILY_FILE)
print(f"daily industries: {daily.index[0].date()} to {daily.index[-1].date()}")
print(f"Saved {FRENCH_INDUSTRY_DAILY_FILE}")
