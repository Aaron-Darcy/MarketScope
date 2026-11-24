from __future__ import annotations

import pathlib
from collections.abc import Callable, Iterator
from datetime import date

import duckdb
import pytest

from marketscope import store
from marketscope.pipeline import LoadReport, load_ffiec, write_ffiec_extract

Writer = Callable[..., pathlib.Path]


@pytest.fixture
def connection(tmp_path: pathlib.Path) -> Iterator[duckdb.DuckDBPyConnection]:
    handle = store.connect(tmp_path / "warehouse.duckdb")
    # BankFind holds one of the two institutions the fixture archives carry, as it holds
    # only the regulatory groups' institutions of the thousands an archive carries.
    store.replace(
        handle,
        "fdic_financials",
        store.FDIC_COLUMNS,
        [("HC:1", 1, 628, date(2023, 12, 31), "1", 100, 90, 10, 1, 0, 85, 5)],
    )
    yield handle
    handle.close()


@pytest.fixture
def extract(tmp_path: pathlib.Path) -> pathlib.Path:
    return tmp_path / "extract" / "call_items.parquet"


def _count(connection: duckdb.DuckDBPyConnection) -> int:
    row = connection.execute("select count(*) from raw.ffiec_call_items").fetchone()
    return int(row[0]) if row else 0


def test_every_archive_in_the_directory_is_loaded(
    tmp_path: pathlib.Path,
    bulk_archive: Writer,
    connection: duckdb.DuckDBPyConnection,
    extract: pathlib.Path,
) -> None:
    archives = tmp_path / "ffiec"
    archives.mkdir()
    bulk_archive(archives, "09302023")
    bulk_archive(archives, "12312023")
    report = LoadReport()

    load_ffiec(connection, report, archives, extract)

    assert report.ok
    assert report.counts["ffiec_call_items"] == _count(connection) == 2 * 14
    assert connection.execute(
        "select count(distinct report_date) from raw.ffiec_call_items"
    ).fetchone() == (2,)


@pytest.mark.parametrize("make", [True, False])
def test_no_archives_is_a_failure_and_keeps_the_previous_load(
    tmp_path: pathlib.Path,
    bulk_archive: Writer,
    connection: duckdb.DuckDBPyConnection,
    extract: pathlib.Path,
    make: bool,
) -> None:
    loaded = tmp_path / "loaded"
    loaded.mkdir()
    bulk_archive(loaded)
    load_ffiec(connection, LoadReport(), loaded, extract)
    extract.unlink()
    empty = tmp_path / "empty"
    if make:
        empty.mkdir()
    report = LoadReport()

    load_ffiec(connection, report, empty, extract)

    assert not report.ok
    assert "no bulk Call Report archives" in report.failures[0]
    assert "no extract" in report.failures[0]
    assert _count(connection) == 14


def test_a_malformed_archive_fails_and_keeps_the_previous_load(
    tmp_path: pathlib.Path,
    bulk_archive: Writer,
    connection: duckdb.DuckDBPyConnection,
    extract: pathlib.Path,
) -> None:
    archives = tmp_path / "ffiec"
    archives.mkdir()
    bulk_archive(archives, "09302023")
    load_ffiec(connection, LoadReport(), archives, extract)
    bulk_archive(archives, "12312023", omit="RCE")
    report = LoadReport()

    load_ffiec(connection, report, archives, extract)

    assert not report.ok
    assert "RCE" in report.failures[0]
    assert "ffiec_call_items" not in report.counts
    assert _count(connection) == 14


def test_reading_the_archives_writes_the_groups_items_to_the_extract(
    tmp_path: pathlib.Path,
    bulk_archive: Writer,
    connection: duckdb.DuckDBPyConnection,
    extract: pathlib.Path,
) -> None:
    archives = tmp_path / "ffiec"
    archives.mkdir()
    bulk_archive(archives, "09302023")
    bulk_archive(archives, "12312023")

    load_ffiec(connection, LoadReport(), archives, extract)

    certs = connection.execute(
        "select distinct cert from read_parquet(?)", [str(extract)]
    ).fetchall()
    assert certs == [(628,)]
    assert connection.execute(
        "select count(*) from read_parquet(?)", [str(extract)]
    ).fetchone() == (2 * 8,)


def test_without_the_archives_the_extract_is_loaded(
    tmp_path: pathlib.Path,
    bulk_archive: Writer,
    connection: duckdb.DuckDBPyConnection,
    extract: pathlib.Path,
) -> None:
    archives = tmp_path / "ffiec"
    archives.mkdir()
    bulk_archive(archives)
    load_ffiec(connection, LoadReport(), archives, extract)
    report = LoadReport()

    load_ffiec(connection, report, tmp_path / "absent", extract)

    assert report.ok
    assert report.counts["ffiec_call_items"] == _count(connection) == 8
    assert connection.execute("select distinct cert from raw.ffiec_call_items").fetchall() == [
        (628,)
    ]


def test_an_unchanged_load_writes_the_same_extract(
    tmp_path: pathlib.Path,
    bulk_archive: Writer,
    connection: duckdb.DuckDBPyConnection,
    extract: pathlib.Path,
) -> None:
    archives = tmp_path / "ffiec"
    archives.mkdir()
    bulk_archive(archives)
    load_ffiec(connection, LoadReport(), archives, extract)
    first = extract.read_bytes()

    write_ffiec_extract(connection, extract)

    assert extract.read_bytes() == first


def test_an_extract_needs_the_bankfind_institutions_to_select_by(
    connection: duckdb.DuckDBPyConnection, extract: pathlib.Path
) -> None:
    connection.execute("delete from raw.fdic_financials")

    with pytest.raises(ValueError, match="no BankFind institutions"):
        write_ffiec_extract(connection, extract)
