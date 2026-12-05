"""Weekly USD data contract and readiness checks for the local MMM prototype."""

import csv
from dataclasses import dataclass, field
from enum import StrEnum
from io import StringIO

import numpy as np
import pandas as pd

from model_fit import CHANNELS

REQUIRED = ["date", "revenue", *CHANNELS]
LABELS = {"revenue": "Revenue", "search_spend": "Search spend", "social_spend": "Social spend", "promo": "Promotion control"}


class Check(StrEnum):
    HISTORY = "Historical Coverage"
    COMPLETENESS = "Data Completeness"
    VARIATION = "Spend Variation"
    CORRELATION = "Channel Spend Correlation"
    CONTROLS = "Control Variables"


@dataclass(frozen=True)
class Finding:
    check: Check
    detail: str
    recommendation: str
    blocking: bool = False

    @property
    def message(self) -> str:
        return f"{self.detail} {self.recommendation}"


@dataclass
class Readiness:
    data: pd.DataFrame | None = None
    findings: list[Finding] = field(default_factory=list)
    sorted_rows: bool = False
    correlation: float | None = None

    @property
    def blockers(self) -> list[str]:
        return [finding.message for finding in self.findings if finding.blocking]

    @property
    def warnings(self) -> list[str]:
        return [finding.message for finding in self.findings if not finding.blocking]

    @property
    def status(self) -> str:
        if self.blockers:
            return "Not Ready"
        if self.warnings:
            return "Ready with Cautions"
        return "Ready"

    def details(self, check: Check) -> str:
        details = [finding.detail for finding in self.findings if finding.check == check]
        if details:
            return " ".join(details)
        if self.data is None:
            return "A result is unavailable for this CSV."
        match check:
            case Check.HISTORY:
                return f"{len(self.data)} consecutive Monday-start weeks."
            case Check.COMPLETENESS:
                return "The weekly dates and required revenue and spend values passed validation."
            case Check.VARIATION:
                return "Both channels meet the demo’s weekly spend variation threshold."
            case Check.CORRELATION:
                return f"Weekly search and social spend have a Pearson correlation of {self.correlation:+.2f}, within the demo’s threshold."
            case Check.CONTROLS:
                return "The CSV includes numeric promotion values that vary across weeks."

    @property
    def recommendations(self) -> list[str]:
        # Fix blocking export issues first. Several findings may share the same action.
        ordered = sorted(self.findings, key=lambda finding: not finding.blocking)
        return list(dict.fromkeys(finding.recommendation for finding in ordered))


def invalid_csv(detail: str, recommendation: str) -> Readiness:
    return Readiness(findings=[Finding(Check.COMPLETENESS, detail, recommendation, blocking=True)])


def read_csv(raw: bytes) -> Readiness:
    """Read UTF-8 records strictly. Never write uploads or echo cell contents."""
    try:
        reader = csv.reader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        header = next(reader, [])
        if len(header) != len(set(header)):
            return invalid_csv("Each column needs a unique header.", "Remove duplicate column names.")
        rows = []
        for row in reader:
            if not row:
                continue
            if len(row) != len(header):
                return invalid_csv(f"CSV line {reader.line_num} has a different number of fields than the header.",
                                   "Give each CSV row the same number of fields as the header.")
            rows.append(row)
    except (UnicodeDecodeError, csv.Error):
        return invalid_csv("The file could not be read as a UTF-8 CSV.",
                           "Export a comma-separated UTF-8 CSV with matching quotation marks and try again.")
    return validate(pd.DataFrame(rows, columns=header))


def validate(frame: pd.DataFrame) -> Readiness:
    result = Readiness()
    missing = [col for col in REQUIRED if col not in frame]
    if missing:
        names = ", ".join(missing)
        return invalid_csv(f"Required columns are missing ({names}).",
                           f"Add the required columns: {names}. Use the sample CSV for the exact headers.")
    columns = REQUIRED + (["promo"] if "promo" in frame else [])
    data = frame[columns].copy()
    dates = data["date"].astype("string")
    parsed = pd.to_datetime(dates.where(dates.str.fullmatch(r"\d{4}-\d{2}-\d{2}")), format="%Y-%m-%d", errors="coerce")
    if parsed.isna().any():
        result.findings.append(Finding(
            Check.COMPLETENESS, "Some dates are missing or invalid.",
            "Enter each week as YYYY-MM-DD (for example, 2024-01-01).", blocking=True,
        ))
    if parsed.dt.day_of_week.dropna().ne(0).any():
        result.findings.append(Finding(
            Check.COMPLETENESS, "Each week must start on Monday.",
            "Re-export Monday-start weekly totals.", blocking=True,
        ))
    if parsed.dropna().duplicated().any():
        result.findings.append(Finding(
            Check.COMPLETENESS, "Duplicate weeks found.",
            "Supply one row per Monday with the correct weekly totals.", blocking=True,
        ))
    if parsed.dropna().sort_values().diff().dt.days.gt(7).any():
        result.findings.append(Finding(
            Check.COMPLETENESS, "Weeks are missing.",
            "Restore the original weekly totals for every Monday in the date range.", blocking=True,
        ))
    data["date"] = parsed
    weeks = parsed.nunique()
    if weeks < 52:
        result.findings.append(Finding(
            Check.HISTORY, f"Only {weeks} distinct dated weeks found.",
            "Supply at least 52 consecutive weeks.", blocking=True,
        ))
    elif weeks < 78:
        result.findings.append(Finding(
            Check.HISTORY, f"Short history ({weeks} weeks). It may capture fewer seasonal patterns.",
            "Include 78 or more weeks when available to cover more seasonal changes.",
        ))
    for col in columns[1:]:
        values = pd.to_numeric(data[col], errors="coerce").astype(float)
        data[col] = values
        if not np.isfinite(values).all():
            result.findings.append(Finding(
                Check.CONTROLS if col == "promo" else Check.COMPLETENESS, f"{LABELS[col]} has missing or invalid values.",
                "Enter a finite number in every row, without currency symbols.", blocking=True,
            ))
        elif col != "promo" and values.lt(0).any():
            result.findings.append(Finding(
                Check.COMPLETENESS, f"{LABELS[col]} contains negative amounts.",
                "Check your export and supply nonnegative weekly USD totals.", blocking=True,
            ))
        elif col == "revenue" and values.nunique() == 1:
            result.findings.append(Finding(
                Check.COMPLETENESS, "Revenue is constant.",
                "Supply weeks with different observed revenue amounts before fitting.", blocking=True,
            ))
        elif col in CHANNELS and len(values):
            if values.nunique() == 1:
                result.findings.append(Finding(
                    Check.VARIATION, f"{LABELS[col]} is constant.",
                    "Use a period with changing weekly spend so its effect can be estimated.", blocking=True,
                ))
            elif values.std(ddof=0) / values.mean() < 0.05:
                result.findings.append(Finding(
                    Check.VARIATION, f"{LABELS[col]} varies very little, which can make its contribution harder to estimate.",
                    "Include weeks with a wider range of spend.",
                ))
    if "promo" not in data:
        result.findings.append(Finding(
            Check.CONTROLS, "Promotion control is missing. If promotions affected revenue, the model may attribute some of that change elsewhere.",
            "Add a numeric promo column if promotions affected revenue.",
        ))
    if result.blockers:
        return result
    if "promo" in data and data["promo"].nunique() == 1:
        result.findings.append(Finding(
            Check.CONTROLS, "Promotion values are constant, so they cannot explain week-to-week revenue changes.",
            "If promotions varied, check that the promo column reflects the actual weekly activity.",
        ))
    corr = data[CHANNELS[0]].corr(data[CHANNELS[1]])
    result.correlation = corr
    if not np.isfinite(corr):
        result.findings.append(Finding(
            Check.CORRELATION, "The weekly spend correlation could not be calculated.",
            "Review both channels for unusually large spend values or inconsistent units.",
        ))
    elif abs(corr) >= 0.85:
        result.findings.append(Finding(
            Check.CORRELATION, f"Search and social spending are strongly correlated ({corr:.2f}), which makes their separate contributions harder to estimate.",
            "Include weeks when budgets changed independently.",
        ))
    result.sorted_rows = not parsed.is_monotonic_increasing
    result.data = data.sort_values("date").reset_index(drop=True)
    return result
