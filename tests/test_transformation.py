import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
import pandas as pd
import pytest

from transform import calculate_ecl


def create_valid_data():
    return pd.DataFrame({
        "loan_id": ["L001", "L002", "L003"],
        "ead": [500000, 750000, 300000],
        "pd": [0.02, 0.04, 0.08],
        "lgd": [0.45, 0.50, 0.60],
        "stage": [1, 2, 3]
    })


def test_ecl_calculation():

    df = create_valid_data()

    result = calculate_ecl(df)

    assert result["ecl"].tolist() == [
        4500.00,
        15000.00,
        14400.00
    ]


def test_ecl_rounding():

    df = pd.DataFrame({
        "ead": [1000],
        "pd": [0.12345],
        "lgd": [0.45678]
    })

    result = calculate_ecl(df)

    assert result["ecl"].iloc[0] == 56.39


def test_empty_dataframe():

    df = pd.DataFrame(
        columns=["loan_id", "ead", "pd", "lgd", "stage"]
    )

    result = calculate_ecl(df)

    assert result.empty


def test_missing_required_column():

    df = pd.DataFrame({
        "loan_id": ["L001"],
        "ead": [500000],
        "pd": [0.02]
    })

    with pytest.raises(
        ValueError,
        match="Missing required columns"
    ):
        calculate_ecl(df)


def test_original_dataframe_not_modified():

    df = create_valid_data()

    original_columns = df.columns.tolist()

    calculate_ecl(df)

    assert df.columns.tolist() == original_columns
    assert "ecl" not in df.columns
