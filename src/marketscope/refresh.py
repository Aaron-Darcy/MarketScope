"""The scheduled refresh: load, build, check freshness, export, and compare with the last export.

Run unattended every week (decision 0055). Each step must succeed before the next runs, and
the committed export in `data/site/` is replaced only once the new one has been compared
with it and accepted, so a run that fails at any point leaves the published tables as they
were.

Usage:
    python -m marketscope.refresh --summary refresh.md
"""

from __future__ import annotations

import argparse
import logging
import subprocess
import sys
import tempfile
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

from marketscope import pipeline, site_data, store
from marketscope.export_changes import compare, summary
from marketscope.store import DATABASE_PATH

logger = logging.getLogger(__name__)

DBT_DIR = Path("transform/dbt")

Command = Callable[[Sequence[str], Path], int]


def run_command(arguments: Sequence[str], directory: Path) -> int:
    logger.info("Running %s in %s", " ".join(arguments), directory)
    return subprocess.run(list(arguments), cwd=directory, check=False).returncode


@dataclass(frozen=True)
class Outcome:
    ok: bool
    stage: str
    detail: str


def load(database: Path) -> Outcome:
    report = pipeline.run(database)
    if not report.ok:
        return Outcome(False, "load", "; ".join(report.failures))
    return Outcome(True, "load", f"{sum(report.counts.values()):,} rows loaded")


def refresh(
    database: Path = DATABASE_PATH,
    published: Path = site_data.SITE_DATA_DIR,
    *,
    loader: Callable[[Path], Outcome] = load,
    command: Command = run_command,
    dbt_dir: Path = DBT_DIR,
    tables: dict[str, tuple[str, ...]] = site_data.SITE_TABLES,
    queries: dict[str, str] = site_data.SITE_QUERIES,
    skip_load: bool = False,
    skip_freshness: bool = False,
) -> tuple[Outcome, str]:
    """Run every step in order and return the first failure, or success, with a summary.

    Skipping the load or the freshness check is for a rebuild on a workstation after a change
    to the models, where the warehouse already holds a load and that load may be weeks old.
    The scheduled refresh skips neither.
    """
    if not skip_load:
        loaded = loader(database)
        if not loaded.ok:
            return loaded, ""

    steps = [("build", ["dbt", "build", "--profiles-dir", "."])]
    if not skip_freshness:
        steps.append(("freshness", ["dbt", "source", "freshness", "--profiles-dir", "."]))
    for stage, arguments in steps:
        if command(arguments, dbt_dir) != 0:
            return Outcome(False, stage, f"{' '.join(arguments)} failed"), ""

    connection = store.connect(database, read_only=True)
    try:
        with tempfile.TemporaryDirectory(dir=published.parent) as staging:
            site_data.export(connection, Path(staging), tables, queries)
            comparison = compare(published, Path(staging))
            text = summary(comparison)
            if not comparison.accepted:
                return Outcome(False, "compare", "; ".join(comparison.refusals)), text
            site_data.export(connection, published, tables, queries)
    finally:
        connection.close()
    return Outcome(True, "export", "the new export replaced the committed one"), text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=DATABASE_PATH)
    parser.add_argument("--summary", type=Path, help="write the comparison here as Markdown")
    parser.add_argument(
        "--skip-load", action="store_true", help="rebuild from the warehouse as it stands"
    )
    parser.add_argument(
        "--skip-freshness", action="store_true", help="do not hold the sources to freshness"
    )
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    outcome, text = refresh(
        args.database, skip_load=args.skip_load, skip_freshness=args.skip_freshness
    )
    if args.summary is not None and text:
        args.summary.write_text(text, encoding="utf-8")
    if text:
        print(text)
    log = logger.info if outcome.ok else logger.error
    log("%s: %s", outcome.stage, outcome.detail)
    return 0 if outcome.ok else 1


if __name__ == "__main__":
    sys.exit(main())
