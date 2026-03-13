"""
Parsing Tools — Standalone utility functions for parsing and normalizing
transaction data from CSV files, PDF bank statements, and raw field values.
"""

import logging
import re
from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd

logger = logging.getLogger(__name__)


def parse_csv_file(file_path: str) -> List[Dict[str, Any]]:
    """
    Read a CSV file and return its contents as a list of dicts.

    Args:
        file_path: Path to the CSV file.

    Returns:
        List of dicts, one per row, with column headers as keys.
    """
    logger.info(f"Parsing CSV file: {file_path}")

    try:
        df = pd.read_csv(file_path)

        # Clean column names: strip whitespace, lowercase
        df.columns = [col.strip() for col in df.columns]

        # Drop completely empty rows
        df = df.dropna(how="all")

        records = df.to_dict(orient="records")
        logger.info(f"Parsed {len(records)} records from CSV ({len(df.columns)} columns)")
        return records

    except FileNotFoundError:
        logger.error(f"CSV file not found: {file_path}")
        raise
    except pd.errors.EmptyDataError:
        logger.warning(f"CSV file is empty: {file_path}")
        return []
    except Exception as e:
        logger.error(f"Failed to parse CSV file {file_path}: {e}")
        raise


def parse_pdf_statement(file_path: str) -> List[Dict[str, Any]]:
    """
    Extract tabular transaction data from a PDF bank statement using pdfplumber.

    Args:
        file_path: Path to the PDF file.

    Returns:
        List of dicts extracted from tables in the PDF.
    """
    logger.info(f"Parsing PDF statement: {file_path}")

    try:
        import pdfplumber
    except ImportError:
        logger.error(
            "pdfplumber is not installed. Install with: pip install pdfplumber"
        )
        raise ImportError(
            "pdfplumber is required for PDF parsing. "
            "Install it with: pip install pdfplumber"
        )

    records: List[Dict[str, Any]] = []

    try:
        with pdfplumber.open(file_path) as pdf:
            logger.info(f"PDF has {len(pdf.pages)} pages")

            for page_num, page in enumerate(pdf.pages):
                tables = page.extract_tables()

                if not tables:
                    logger.debug(f"No tables found on page {page_num + 1}")
                    continue

                for table_idx, table in enumerate(tables):
                    if not table or len(table) < 2:
                        continue

                    # Use first row as headers
                    raw_headers = table[0]
                    headers = [
                        str(h).strip().lower().replace(" ", "_")
                        if h else f"column_{i}"
                        for i, h in enumerate(raw_headers)
                    ]

                    for row_idx, row in enumerate(table[1:]):
                        if not any(cell for cell in row if cell):
                            continue  # Skip empty rows

                        record = {}
                        for col_idx, header in enumerate(headers):
                            if col_idx < len(row):
                                value = row[col_idx]
                                record[header] = value.strip() if isinstance(value, str) else value
                            else:
                                record[header] = None

                        records.append(record)

                    logger.debug(
                        f"Page {page_num + 1}, table {table_idx + 1}: "
                        f"extracted {len(table) - 1} rows"
                    )

        logger.info(f"Total records extracted from PDF: {len(records)}")
        return records

    except FileNotFoundError:
        logger.error(f"PDF file not found: {file_path}")
        raise
    except Exception as e:
        logger.error(f"Failed to parse PDF {file_path}: {e}")
        raise


def normalize_amount(amount_str: Any) -> float:
    """
    Clean and convert an amount value (string or numeric) to a float.
    Handles currency symbols, commas, whitespace, and common formatting.

    Args:
        amount_str: Raw amount value (e.g., '$1,234.56', '1 234.56', '(500.00)').

    Returns:
        Cleaned float amount.
    """
    if isinstance(amount_str, (int, float)):
        return round(float(amount_str), 2)

    if amount_str is None:
        return 0.0

    raw = str(amount_str).strip()

    if not raw:
        return 0.0

    # Check for negative amounts in parentheses: (500.00) -> -500.00
    is_negative = False
    if raw.startswith("(") and raw.endswith(")"):
        is_negative = True
        raw = raw[1:-1]

    # Check for negative sign or CR/DR indicators
    if raw.startswith("-") or raw.upper().endswith("DR"):
        is_negative = True

    # Remove currency symbols and common prefixes
    raw = re.sub(r"[A-Za-z$\u00a3\u20ac\u00a5]", "", raw)

    # Remove commas and spaces used as thousand separators
    raw = raw.replace(",", "").replace(" ", "")

    # Remove any remaining non-numeric characters except decimal point and minus
    raw = re.sub(r"[^\d.\-]", "", raw)

    try:
        value = float(raw)
        if is_negative:
            value = -abs(value)
        return round(value, 2)
    except ValueError:
        logger.warning(f"Could not parse amount: '{amount_str}' -> cleaned: '{raw}'")
        return 0.0


def normalize_date(date_str: Any) -> str:
    """
    Parse various date formats and return a standardized ISO format string.

    Supported formats include:
    - ISO: 2026-03-01, 2026-03-01T10:30:00
    - Common: 01/03/2026, 03/01/2026, 01-03-2026
    - Verbose: 01 Mar 2026, March 1, 2026
    - Timestamp: 1709251200 (Unix)

    Args:
        date_str: Raw date string in any common format.

    Returns:
        ISO formatted date string (YYYY-MM-DDTHH:MM:SS).
    """
    if isinstance(date_str, datetime):
        return date_str.isoformat()

    if date_str is None:
        return datetime.utcnow().isoformat()

    raw = str(date_str).strip()

    if not raw:
        return datetime.utcnow().isoformat()

    # Try Unix timestamp
    try:
        ts = float(raw)
        if ts > 1e12:  # Milliseconds
            ts = ts / 1000
        if 1e9 < ts < 2e10:  # Valid Unix timestamp range
            return datetime.utcfromtimestamp(ts).isoformat()
    except (ValueError, OSError):
        pass

    # Try common date formats
    date_formats = [
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%d/%m/%Y %H:%M:%S",
        "%d/%m/%Y",
        "%m/%d/%Y %H:%M:%S",
        "%m/%d/%Y",
        "%d-%m-%Y %H:%M:%S",
        "%d-%m-%Y",
        "%d %b %Y",
        "%d %B %Y",
        "%b %d, %Y",
        "%B %d, %Y",
        "%Y%m%d",
    ]

    for fmt in date_formats:
        try:
            parsed = datetime.strptime(raw, fmt)
            return parsed.isoformat()
        except ValueError:
            continue

    logger.warning(f"Could not parse date: '{date_str}', returning as-is")
    return raw


def normalize_name(name: Any) -> str:
    """
    Normalize a person/entity name by stripping whitespace, converting to
    lowercase, removing extra spaces, and applying title case.

    Args:
        name: Raw name string.

    Returns:
        Cleaned, title-cased name string.
    """
    if name is None:
        return ""

    raw = str(name).strip()

    if not raw:
        return ""

    # Collapse multiple spaces into one
    cleaned = " ".join(raw.split())

    # Remove any non-alphanumeric characters except spaces, hyphens, apostrophes
    cleaned = re.sub(r"[^a-zA-Z\s\-\']", "", cleaned)

    # Collapse spaces again after character removal
    cleaned = " ".join(cleaned.split())

    # Convert to title case
    cleaned = cleaned.title()

    return cleaned
