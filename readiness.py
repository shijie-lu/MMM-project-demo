"""Weekly USD data contract and readiness checks for the local MMM prototype."""

import csv
from dataclasses import dataclass, field
from io import StringIO

import numpy as np
import pandas as pd

from model_fit import CHANNELS

REQUIRED = ["date", "revenue", *CHANNELS]
LABELS = {"revenue": "Revenue", "search_spend": "Search spend", "social_spend": "Social spend", "promo": "Promotion control"}


@dataclass
class Readiness:
    data: pd.DataFrame | None = None
    blockers: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    sorted_rows: bool = False


def read_csv(raw: bytes) -> Readiness:
    """Read UTF-8 records strictly. Never write uploads or echo cell contents."""
    try:
        reader = csv.reader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        header = next(reader, [])
        if len(header) != len(set(header)):
            return Readiness(blockers=["Each column needs a unique header. Remove duplicate column names."])
        rows = []
        for row in reader:
            if not row:
                continue
            if len(row) != len(header):
                return Readiness(blockers=[f"Check CSV line {reader.line_num}. Each row needs the same number of fields as the header."])
            rows.append(row)
    except (UnicodeDecodeError, csv.Error):
        return Readiness(blockers=["Export a comma-separated UTF-8 CSV with matching quotation marks and try again."])
    return validate(pd.DataFrame(rows, columns=header))


def validate(frame: pd.DataFrame) -> Readiness:
    result = Readiness()
    missing = [col for col in REQUIRED if col not in frame]
    if missing:
        result.blockers.append("Add the required columns: " + ", ".join(missing) + ". Use the sample CSV for the exact headers.")
        return result
    columns = REQUIRED + (["promo"] if "promo" in frame else [])
    data = frame[columns].copy()
    dates = data["date"].astype("string")
    parsed = pd.to_datetime(dates.where(dates.str.fullmatch(r"\d{4}-\d{2}-\d{2}")), format="%Y-%m-%d", errors="coerce")
    if parsed.isna().any():
        result.blockers.append("Some dates are missing or invalid. Enter each week as YYYY-MM-DD (for example, 2024-01-01).")
    if parsed.dt.day_of_week.dropna().ne(0).any():
        result.blockers.append("Each week must start on Monday. Re-export Monday-start weekly totals.")
    if parsed.dropna().duplicated().any():
        result.blockers.append("Duplicate weeks found. Supply one row per Monday with the correct weekly totals.")
    if parsed.dropna().sort_values().diff().dt.days.gt(7).any():
        result.blockers.append("Weeks are missing. Restore the original weekly totals for every Monday in the date range.")
    data["date"] = parsed
    weeks = parsed.nunique()
    if weeks < 52:
        result.blockers.append(f"Only {weeks} distinct dated weeks found. Supply at least 52 consecutive weeks.")
    elif weeks < 78:
        result.warnings.append(f"Short history ({weeks} weeks). Include 78 or more weeks when available to cover more seasonal changes.")
    for col in columns[1:]:
        values = pd.to_numeric(data[col], errors="coerce").astype(float)
        data[col] = values
        if not np.isfinite(values).all():
            result.blockers.append(f"{LABELS[col]} has missing or invalid values. Enter a finite number in every row, without currency symbols.")
        elif col != "promo" and values.lt(0).any():
            result.blockers.append(f"{LABELS[col]} contains negative amounts. Check your export and supply nonnegative weekly USD totals.")
        elif col == "revenue" and values.nunique() == 1:
            result.blockers.append("Revenue is constant. Supply weeks with different observed revenue amounts before fitting.")
        elif col in CHANNELS and len(values):
            if values.nunique() == 1:
                result.blockers.append(f"{LABELS[col]} is constant. Use a period with changing weekly spend so its effect can be estimated.")
            elif values.std(ddof=0) / values.mean() < 0.05:
                result.warnings.append(f"{LABELS[col]} varies very little. Include weeks with a wider range of spend.")
    if "promo" not in data:
        result.warnings.append("Promotion control is missing. Add a numeric promo column if promotions affected revenue.")
    if result.blockers:
        return result
    corr = data[CHANNELS[0]].corr(data[CHANNELS[1]])
    if abs(corr) >= 0.85:
        result.warnings.append(f"Search and social spending are strongly correlated ({corr:.2f}). Include weeks when budgets changed independently.")
    result.sorted_rows = not parsed.is_monotonic_increasing
    result.data = data.sort_values("date").reset_index(drop=True)
    return result
