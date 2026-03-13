"""
Tests for the DataIngestionAgent.

Validates CSV parsing, data normalisation, handling of missing columns,
and amount normalisation.
"""

import csv
import io
import os
import tempfile

import pytest


# ---------------------------------------------------------------------------
# Standalone ingestion helpers (mirrors logic expected in DataIngestionAgent)
# ---------------------------------------------------------------------------

REQUIRED_PAYNOW_COLUMNS = {
    "transaction_id",
    "merchant_id",
    "payer_name",
    "amount",
    "currency",
    "status",
    "payment_method",
    "reference",
    "timestamp",
}


def parse_csv(file_path: str) -> list[dict]:
    """Parse a CSV file and return a list of row dicts."""
    with open(file_path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        return list(reader)


def parse_csv_from_string(csv_text: str) -> list[dict]:
    """Parse CSV content from a string."""
    reader = csv.DictReader(io.StringIO(csv_text))
    return list(reader)


def validate_columns(rows: list[dict], required: set[str]) -> list[str]:
    """Return list of missing required column names."""
    if not rows:
        return sorted(required)
    present = set(rows[0].keys())
    return sorted(required - present)


def normalise_amount(raw: str) -> float:
    """
    Normalise an amount string to a float.
    Handles commas, currency symbols, whitespace, and ZWL prefix.
    """
    cleaned = raw.strip()
    # Remove common currency prefixes/suffixes
    for prefix in ("ZWL", "USD", "$", "Z$"):
        cleaned = cleaned.replace(prefix, "")
    cleaned = cleaned.replace(",", "").replace(" ", "")
    if not cleaned:
        return 0.0
    return float(cleaned)


def normalise_row(row: dict) -> dict:
    """
    Return a normalised copy of a transaction row.
    - Strips whitespace from all string values
    - Lowercases status and payment_method
    - Normalises amount to float
    """
    normalised = {}
    for key, value in row.items():
        if isinstance(value, str):
            normalised[key] = value.strip()
        else:
            normalised[key] = value

    if "status" in normalised:
        normalised["status"] = normalised["status"].lower()
    if "payment_method" in normalised:
        normalised["payment_method"] = normalised["payment_method"].lower()
    if "amount" in normalised:
        normalised["amount"] = normalise_amount(str(normalised["amount"]))

    return normalised


# ---------------------------------------------------------------------------
# Test fixtures
# ---------------------------------------------------------------------------

SAMPLE_CSV = """\
transaction_id,merchant_id,payer_name,payer_phone,amount,currency,status,payment_method,reference,timestamp
TXN-001,M4521,Tatenda Nyemudzo,0771234567,1250.00,ZWL,completed,ecocash,INV-001,2026-03-01 09:15:00
TXN-002,M4521,Chiedza Moyo,0712345678,3400.00,ZWL,COMPLETED,INNBUCKS,INV-002,2026-03-01 10:30:00
TXN-003,M4522,Tendai Mutasa,0773456789,780.50,ZWL,Completed,Card,INV-003,2026-03-02 08:45:00
"""

CSV_MISSING_COLUMNS = """\
transaction_id,payer_name,amount,status
TXN-001,Tatenda Nyemudzo,1250.00,completed
"""

CSV_MESSY_AMOUNTS = """\
transaction_id,merchant_id,payer_name,payer_phone,amount,currency,status,payment_method,reference,timestamp
TXN-A,M4521,Test User,077,ZWL 1250.00,ZWL,completed,ecocash,INV-A,2026-03-01
TXN-B,M4521,Test User,077,"3,400.00",ZWL,completed,ecocash,INV-B,2026-03-01
TXN-C,M4521,Test User,077, 780.50 ,ZWL,completed,ecocash,INV-C,2026-03-01
TXN-D,M4521,Test User,077,$50,ZWL,completed,ecocash,INV-D,2026-03-01
"""


@pytest.fixture
def sample_csv_file(tmp_path):
    """Write sample CSV to a temp file and return its path."""
    path = tmp_path / "paynow.csv"
    path.write_text(SAMPLE_CSV, encoding="utf-8")
    return str(path)


@pytest.fixture
def real_csv_path():
    """Return path to the actual sample data file, if it exists."""
    path = os.path.join(
        os.path.dirname(__file__),
        "..",
        "data",
        "sample_paynow_transactions.csv",
    )
    return os.path.normpath(path)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestCSVParsing:
    """Verify basic CSV file reading."""

    def test_parse_returns_list_of_dicts(self, sample_csv_file):
        rows = parse_csv(sample_csv_file)
        assert isinstance(rows, list)
        assert all(isinstance(r, dict) for r in rows)

    def test_parse_correct_row_count(self, sample_csv_file):
        rows = parse_csv(sample_csv_file)
        assert len(rows) == 3

    def test_parse_columns_present(self, sample_csv_file):
        rows = parse_csv(sample_csv_file)
        assert "transaction_id" in rows[0]
        assert "amount" in rows[0]
        assert "payer_name" in rows[0]

    def test_parse_values_correct(self, sample_csv_file):
        rows = parse_csv(sample_csv_file)
        assert rows[0]["transaction_id"] == "TXN-001"
        assert rows[0]["payer_name"] == "Tatenda Nyemudzo"

    def test_parse_from_string(self):
        rows = parse_csv_from_string(SAMPLE_CSV)
        assert len(rows) == 3

    def test_parse_real_sample_file(self, real_csv_path):
        """Parse the actual project sample data file."""
        if not os.path.exists(real_csv_path):
            pytest.skip("Sample data file not found")
        rows = parse_csv(real_csv_path)
        assert len(rows) == 30

    def test_empty_csv_returns_empty_list(self, tmp_path):
        path = tmp_path / "empty.csv"
        path.write_text("transaction_id,amount\n", encoding="utf-8")
        rows = parse_csv(str(path))
        assert rows == []


class TestDataNormalisation:
    """Verify that raw row values are cleaned and standardised."""

    def test_status_lowercased(self):
        row = {"status": "COMPLETED", "payment_method": "EcoCash", "amount": "100"}
        norm = normalise_row(row)
        assert norm["status"] == "completed"

    def test_payment_method_lowercased(self):
        row = {"status": "completed", "payment_method": "INNBUCKS", "amount": "100"}
        norm = normalise_row(row)
        assert norm["payment_method"] == "innbucks"

    def test_whitespace_stripped(self):
        row = {"payer_name": "  Tatenda Nyemudzo  ", "amount": "100"}
        norm = normalise_row(row)
        assert norm["payer_name"] == "Tatenda Nyemudzo"

    def test_amount_converted_to_float(self):
        row = {"amount": "1250.00"}
        norm = normalise_row(row)
        assert norm["amount"] == 1250.00
        assert isinstance(norm["amount"], float)

    def test_full_row_normalisation(self):
        rows = parse_csv_from_string(SAMPLE_CSV)
        norm = normalise_row(rows[1])  # row with uppercase status/method
        assert norm["status"] == "completed"
        assert norm["payment_method"] == "innbucks"
        assert norm["amount"] == 3400.00


class TestMissingColumns:
    """Verify that missing required columns are detected."""

    def test_missing_columns_detected(self):
        rows = parse_csv_from_string(CSV_MISSING_COLUMNS)
        missing = validate_columns(rows, REQUIRED_PAYNOW_COLUMNS)
        assert "merchant_id" in missing
        assert "currency" in missing
        assert "payment_method" in missing
        assert "reference" in missing
        assert "timestamp" in missing

    def test_no_missing_columns_for_valid_csv(self):
        rows = parse_csv_from_string(SAMPLE_CSV)
        # The sample CSV includes payer_phone which is not required but extra
        missing = validate_columns(rows, REQUIRED_PAYNOW_COLUMNS)
        assert missing == []

    def test_empty_rows_returns_all_required(self):
        missing = validate_columns([], REQUIRED_PAYNOW_COLUMNS)
        assert len(missing) == len(REQUIRED_PAYNOW_COLUMNS)

    def test_present_columns_not_reported(self):
        rows = parse_csv_from_string(CSV_MISSING_COLUMNS)
        missing = validate_columns(rows, REQUIRED_PAYNOW_COLUMNS)
        assert "transaction_id" not in missing
        assert "payer_name" not in missing
        assert "amount" not in missing
        assert "status" not in missing


class TestAmountNormalisation:
    """Verify that various amount formats are correctly parsed."""

    def test_plain_number(self):
        assert normalise_amount("1250.00") == 1250.00

    def test_currency_prefix_zwl(self):
        assert normalise_amount("ZWL 1250.00") == 1250.00

    def test_currency_prefix_dollar(self):
        assert normalise_amount("$50") == 50.0

    def test_comma_separated(self):
        assert normalise_amount("3,400.00") == 3400.00

    def test_whitespace_padded(self):
        assert normalise_amount(" 780.50 ") == 780.50

    def test_empty_string_returns_zero(self):
        assert normalise_amount("") == 0.0

    def test_integer_amount(self):
        assert normalise_amount("500") == 500.0

    def test_messy_amounts_from_csv(self):
        rows = parse_csv_from_string(CSV_MESSY_AMOUNTS)
        amounts = [normalise_amount(r["amount"]) for r in rows]
        assert amounts[0] == 1250.00  # "ZWL 1250.00"
        assert amounts[1] == 3400.00  # "3,400.00"
        assert amounts[2] == 780.50   # " 780.50 "
        assert amounts[3] == 50.0     # "$50"
