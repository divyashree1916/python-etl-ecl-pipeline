
import pandas as pd
import pytest

from validate import validate_loan_data


def create_loan_data(**overrides):

    record = {
        "loan_id": "L001",
        "ead": 500000,
        "pd": 0.02,
        "lgd": 0.45,
        "stage": 1,
        "reporting_date": "2026-10-31"
    }

    record.update(overrides)

    return pd.DataFrame([record])


def test_valid_loan_record():

    df = create_loan_data()

    valid_df, rejected_df = validate_loan_data(df)

    assert len(valid_df) == 1
    assert len(rejected_df) == 0


def test_missing_loan_id():

    df = create_loan_data(loan_id=None)

    valid_df, rejected_df = validate_loan_data(df)

    assert len(valid_df) == 0
    assert "Missing loan_id" in rejected_df.iloc[0]["rejection_reason"]


def test_invalid_ead():

    df = create_loan_data(ead=-100)

    valid_df, rejected_df = validate_loan_data(df)

    assert len(valid_df) == 0
    assert "EAD must be greater than zero" in rejected_df.iloc[0]["rejection_reason"]


def test_invalid_pd():

    df = create_loan_data(pd=1.20)

    valid_df, rejected_df = validate_loan_data(df)

    assert len(valid_df) == 0
    assert "PD must be between 0 and 1" in rejected_df.iloc[0]["rejection_reason"]


def test_missing_lgd():

    df = create_loan_data(lgd=None)

    valid_df, rejected_df = validate_loan_data(df)

    assert len(valid_df) == 0
    assert "Missing LGD" in rejected_df.iloc[0]["rejection_reason"]


def test_invalid_stage():

    df = create_loan_data(stage=4)

    valid_df, rejected_df = validate_loan_data(df)

    assert len(valid_df) == 0
    assert "Stage must be 1, 2 or 3" in rejected_df.iloc[0]["rejection_reason"]


def test_empty_dataframe():

    df = pd.DataFrame(
        columns=["loan_id", "ead", "pd", "lgd", "stage"]
    )

    valid_df, rejected_df = validate_loan_data(df)

    assert len(valid_df) == 0
    assert len(rejected_df) == 0


def test_missing_required_column():

    df = pd.DataFrame({
        "loan_id": ["L001"],
        "ead": [500000],
        "pd": [0.02]
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_loan_data(df)
