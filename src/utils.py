import datetime as _dt
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
LOG_PATH = ROOT / "logs" / "runlog.txt"


def log_step(message: str) -> None:
    """Append a timestamped message to the run log."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    timestamp = _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")


def set_seed(seed: int = 4200) -> None:
    np.random.seed(seed)


def load_pwt_data() -> pd.DataFrame | None:
    """Load PWT data from data/ as .xlsx or .dta; return None if missing."""
    data_dir = ROOT / "data"
    xlsx_path = data_dir / "pwt110-2.xlsx"
    dta_path = data_dir / "pwt110.dta"

    if xlsx_path.exists():
        log_step(f"Loading PWT data from {xlsx_path}.")
        try:
            return pd.read_excel(xlsx_path, sheet_name="Data")
        except Exception as exc:  # pragma: no cover
            log_step(f"Failed to read Excel file: {exc}")
            raise

    if dta_path.exists():
        log_step(f"Loading PWT data from {dta_path}.")
        return pd.read_stata(dta_path)

    log_step("PWT data not found in data/.")
    return None


def prepare_pwt(df: pd.DataFrame) -> pd.DataFrame:
    """Filter countries and drop missing values for required variables."""
    required = ["rgdpo", "rkna", "emp", "avh", "hc", "labsh", "countrycode", "year"]
    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    keep = ["CHN", "IND", "KOR", "USA", "JPN", "DEU", "GBR", "BRA", "MEX"]
    df = df.loc[df["countrycode"].isin(keep)].copy()

    df = df.dropna(subset=["rgdpo", "rkna", "emp", "avh", "hc", "labsh"])
    df = df.sort_values(["countrycode", "year"])
    log_step(f"Filtered to 9 countries and dropped missing rows. Rows: {len(df)}.")
    return df


def add_growth_accounting(df: pd.DataFrame) -> pd.DataFrame:
    """Compute growth rates and contributions for growth accounting."""
    df = df.copy()
    df["alpha"] = 1.0 - df["labsh"]
    df["Q"] = df["emp"] * df["avh"]
    df["H"] = df["hc"]
    df["K"] = df["rkna"]
    df["Y"] = df["rgdpo"]

    for var in ["Y", "K", "Q", "H"]:
        df[f"g_{var}"] = (
            df.groupby("countrycode")[var]
            .apply(lambda s: np.log(s) - np.log(s.shift(1)))
            .reset_index(level=0, drop=True)
        )

    df["contrib_K"] = df["alpha"] * df["g_K"]
    df["contrib_Q"] = (1.0 - df["alpha"]) * df["g_Q"]
    df["contrib_H"] = (1.0 - df["alpha"]) * df["g_H"]
    df["contrib_A"] = df["g_Y"] - df["contrib_K"] - df["contrib_Q"] - df["contrib_H"]

    log_step("Computed growth rates and growth accounting contributions.")
    return df


def average_decomposition(df: pd.DataFrame, country: str, start: int, end: int) -> pd.Series:
    """Average growth and contributions for a country in a period."""
    mask = (df["countrycode"] == country) & (df["year"] >= start) & (df["year"] <= end)
    sub = df.loc[mask].dropna(subset=["g_Y"])
    if sub.empty:
        raise ValueError(f"No data for {country} in {start}-{end}.")
    avg = sub[["g_Y", "contrib_K", "contrib_Q", "contrib_H", "contrib_A"]].mean()
    avg.name = f"{country}_{start}_{end}"
    return avg
