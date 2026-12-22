from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = ROOT / "data/processed/nse_5y_50_stocks.csv"

EXPECTED_COLUMNS = [
    "date",
    "ticker",
    "open",
    "high",
    "low",
    "close",
    "volume",
]


@pytest.fixture(scope="module")
def data():
    assert DATA_FILE.exists(), f"Dataset not found: {DATA_FILE}"

    df = pd.read_csv(DATA_FILE)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    return df


def test_dataset_not_empty(data):
    assert len(data) > 0


def test_exact_columns(data):
    assert list(data.columns) == EXPECTED_COLUMNS


def test_50_unique_stocks(data):
    assert data["ticker"].nunique() == 50


def test_no_missing_values(data):
    assert not data.isnull().any().any()


def test_no_duplicate_records(data):
    assert not data.duplicated(["date", "ticker"]).any()


def test_numeric_columns_are_valid(data):
    columns = ["open", "high", "low", "close", "volume"]

    for col in columns:
        values = pd.to_numeric(data[col], errors="coerce")
        assert values.notna().all()
        assert np.isfinite(values).all()


def test_prices_are_positive(data):
    columns = ["open", "high", "low", "close"]

    assert (data[columns] > 0).all().all()


def test_ohlc_relationship(data):
    assert (
        data["high"] >= data[["open", "low", "close"]].max(axis=1)
    ).all()

    assert (
        data["low"] <= data[["open", "high", "close"]].min(axis=1)
    ).all()


def test_volume_is_non_negative(data):
    assert (data["volume"] >= 0).all()


def test_dates_are_valid(data):
    assert data["date"].notna().all()


def test_data_is_sorted(data):
    expected = data.sort_values(
        ["date", "ticker"]
    ).reset_index(drop=True)

    actual = data.reset_index(drop=True)

    pd.testing.assert_frame_equal(actual, expected)
