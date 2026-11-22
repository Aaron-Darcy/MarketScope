"""The generated dbt documentation describes every model and every column it lists.

dbt does not require a description of anything, so a model or column added without one
appears in the generated docs as a bare name. These tests read the schema files rather than
the warehouse, so they run in CI, and hold every column of the tables the site publishes to
being listed, since those are the columns a reader of the site may look up.
"""

from __future__ import annotations

from pathlib import Path
from typing import TypedDict

import duckdb
import pytest
import yaml

DBT = Path(__file__).resolve().parents[1] / "transform" / "dbt"
EXPORT = Path(__file__).resolve().parents[1] / "data" / "site"


class Column(TypedDict, total=False):
    name: str
    description: str


class Model(TypedDict, total=False):
    name: str
    description: str
    columns: list[Column]


def documented_models() -> dict[str, Model]:
    models: dict[str, Model] = {}
    for path in sorted((DBT / "models").rglob("*.yml")):
        schema = yaml.safe_load(path.read_text(encoding="utf-8"))
        for model in schema.get("models", []):
            models[model["name"]] = model
    return models


MODELS = documented_models()
MODEL_FILES = sorted(
    path.stem for path in (DBT / "models").rglob("*") if path.suffix in {".sql", ".py"}
)


@pytest.mark.parametrize("name", MODEL_FILES)
def test_every_model_is_described(name: str) -> None:
    assert name in MODELS, f"{name} has no entry in a schema file"
    assert MODELS[name].get("description", "").strip(), f"{name} has no description"


@pytest.mark.parametrize("name", sorted(MODELS))
def test_every_listed_column_is_described(name: str) -> None:
    bare = [
        column["name"]
        for column in MODELS[name].get("columns", [])
        if not column.get("description", "").strip()
    ]
    assert not bare, f"{name} lists columns without a description: {bare}"


@pytest.mark.parametrize("path", sorted(EXPORT.glob("*.parquet")), ids=lambda path: path.stem)
def test_every_published_column_is_listed(path: Path) -> None:
    model = MODELS.get(path.stem)
    if model is None:
        pytest.skip(f"{path.stem} is written by a run hook, not built as a model")
    published = [
        row[0]
        for row in duckdb.connect()
        .execute("describe select * from read_parquet(?)", [str(path)])
        .fetchall()
    ]
    listed = {column["name"] for column in model.get("columns", [])}
    missing = [column for column in published if column not in listed]
    assert not missing, f"{path.stem} publishes columns its schema file does not list: {missing}"
