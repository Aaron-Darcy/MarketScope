"""Compare a new export of the site's tables with the one committed before it.

Specification 7.2 asks for row-count and tier-coverage change detection between runs. The
committed export is the record of the last run, so a new one is compared with it before it
replaces it. The data only accumulates: a new quarter adds rows and a restatement changes
values in place. A table that loses rows, or a panel whose tier 1 share falls, more often
means a load that half failed than a change in the filings, and is refused until a person
has looked (decision 0055).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import duckdb

# A table may lose this share of its rows, as when a filer's restatement merges two periods,
# before the export is refused.
ROW_LOSS_ALLOWED = 0.02

# The tier 1 share of the panel's bank-quarters may fall by this much, in share points.
TIER_1_FALL_ALLOWED = 0.02

TIER_TABLE = "fct_bank_quarter"


def table_counts(directory: Path) -> dict[str, int]:
    """Rows in each exported table, by the file's name."""
    connection = duckdb.connect()
    try:
        return {
            path.stem: int(
                connection.execute("select count(*) from read_parquet(?)", [str(path)]).fetchall()[
                    0
                ][0]
            )
            for path in sorted(directory.glob("*.parquet"))
        }
    finally:
        connection.close()


def tier_shares(directory: Path) -> dict[str, float]:
    """The share of the panel's bank-quarters at each tier, `none` for no cost."""
    path = directory / f"{TIER_TABLE}.parquet"
    if not path.is_file():
        raise FileNotFoundError(f"{path} is missing; tier coverage cannot be compared")
    connection = duckdb.connect()
    try:
        rows = connection.execute(
            """
            select coalesce(metric_tier, 'none'), count(*) / sum(count(*)) over ()
            from read_parquet(?)
            group by 1
            """,
            [str(path)],
        ).fetchall()
    finally:
        connection.close()
    return {str(tier): float(share) for tier, share in rows}


@dataclass(frozen=True)
class Comparison:
    previous_counts: dict[str, int]
    current_counts: dict[str, int]
    previous_tiers: dict[str, float]
    current_tiers: dict[str, float]
    refusals: list[str] = field(default_factory=list)

    @property
    def accepted(self) -> bool:
        return not self.refusals


def compare(previous: Path, current: Path) -> Comparison:
    """Set a new export beside the committed one and list what would stop it replacing it."""
    before, after = table_counts(previous), table_counts(current)
    tiers_before, tiers_after = tier_shares(previous), tier_shares(current)
    refusals: list[str] = []

    for table in sorted(set(before) - set(after)):
        refusals.append(f"{table} was exported before and is missing now")
    for table in sorted(set(before) & set(after)):
        if before[table] and (before[table] - after[table]) / before[table] > ROW_LOSS_ALLOWED:
            refusals.append(
                f"{table} fell from {before[table]:,} rows to {after[table]:,}, more than "
                f"{ROW_LOSS_ALLOWED:.0%} of them"
            )
    fall = tiers_before.get("1", 0.0) - tiers_after.get("1", 0.0)
    if fall > TIER_1_FALL_ALLOWED:
        refusals.append(
            f"the tier 1 share of bank-quarters fell from {tiers_before.get('1', 0.0):.1%} to "
            f"{tiers_after.get('1', 0.0):.1%}"
        )
    return Comparison(before, after, tiers_before, tiers_after, refusals)


def summary(comparison: Comparison) -> str:
    """The comparison as Markdown, for the description of the refresh's pull request."""
    lines = ["| Table | Rows before | Rows now | Change |", "|---|---:|---:|---:|"]
    for table in sorted(set(comparison.previous_counts) | set(comparison.current_counts)):
        before = comparison.previous_counts.get(table)
        after = comparison.current_counts.get(table)
        change = "new" if before is None else "gone" if after is None else f"{after - before:+,}"
        lines.append(
            f"| `{table}` | {'' if before is None else f'{before:,}'} | "
            f"{'' if after is None else f'{after:,}'} | {change} |"
        )
    lines += ["", "| Tier | Share before | Share now |", "|---|---:|---:|"]
    for tier in ("1", "2", "3", "X", "none"):
        lines.append(
            f"| {tier} | {comparison.previous_tiers.get(tier, 0.0):.1%} | "
            f"{comparison.current_tiers.get(tier, 0.0):.1%} |"
        )
    if comparison.refusals:
        lines += ["", "**Refused:**", *(f"- {reason}" for reason in comparison.refusals)]
    return "\n".join(lines) + "\n"
