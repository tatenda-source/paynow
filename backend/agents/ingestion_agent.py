"""
DataIngestionAgent — Handles ingestion and normalization of transaction data
from multiple sources: Paynow API, bank statements (CSV/PDF), and merchant records.
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd

from backend.models.schemas import Transaction, TransactionStatus

logger = logging.getLogger(__name__)


class DataIngestionAgent:
    """
    Agent responsible for ingesting transaction data from heterogeneous sources
    and normalizing them into a unified Transaction format.
    """

    def __init__(self):
        self.supported_csv_columns = [
            "transaction_id", "id", "ref", "reference",
            "amount", "date", "timestamp", "time",
            "name", "payer", "payer_name", "customer",
            "status", "currency", "method", "payment_method",
        ]

    def ingest_paynow(self, api_url: str, api_key: str) -> List[Transaction]:
        """
        Fetch transactions from the Paynow API.
        Currently mocked — returns realistic sample data.

        Args:
            api_url: The Paynow API endpoint URL.
            api_key: API authentication key.

        Returns:
            List of Transaction objects from the Paynow source.
        """
        logger.info(f"Fetching transactions from Paynow API: {api_url}")

        # Mock HTTP call — in production this would use requests/httpx
        mock_response = [
            {
                "id": "PN-20260301-001",
                "merchant_id": "MERCH-001",
                "amount": 25.00,
                "currency": "USD",
                "timestamp": "2026-03-01T10:30:00",
                "source": "paynow",
                "status": "completed",
                "reference": "INV-2026-0301",
                "payer_name": "John Moyo",
                "payment_method": "ecocash",
            },
            {
                "id": "PN-20260301-002",
                "merchant_id": "MERCH-001",
                "amount": 150.50,
                "currency": "USD",
                "timestamp": "2026-03-01T11:15:00",
                "source": "paynow",
                "status": "completed",
                "reference": "INV-2026-0302",
                "payer_name": "Tafadzwa Ncube",
                "payment_method": "innbucks",
            },
            {
                "id": "PN-20260301-003",
                "merchant_id": "MERCH-001",
                "amount": 42.75,
                "currency": "USD",
                "timestamp": "2026-03-01T14:00:00",
                "source": "paynow",
                "status": "failed",
                "reference": "INV-2026-0303",
                "payer_name": "Rumbidzai Chikwanha",
                "payment_method": "ecocash",
            },
            {
                "id": "PN-20260302-001",
                "merchant_id": "MERCH-001",
                "amount": 89.99,
                "currency": "USD",
                "timestamp": "2026-03-02T09:45:00",
                "source": "paynow",
                "status": "completed",
                "reference": "INV-2026-0304",
                "payer_name": "Blessing Mutasa",
                "payment_method": "card",
            },
            {
                "id": "PN-20260302-002",
                "merchant_id": "MERCH-001",
                "amount": 25.00,
                "currency": "USD",
                "timestamp": "2026-03-02T16:20:00",
                "source": "paynow",
                "status": "completed",
                "reference": "INV-2026-0305",
                "payer_name": "John Moyo",
                "payment_method": "ecocash",
            },
        ]

        transactions = []
        for record in mock_response:
            tx = Transaction(
                id=record["id"],
                merchant_id=record["merchant_id"],
                amount=record["amount"],
                currency=record["currency"],
                timestamp=datetime.fromisoformat(record["timestamp"]),
                source=record["source"],
                status=TransactionStatus(record["status"]),
                reference=record["reference"],
                payer_name=record["payer_name"],
                payment_method=record["payment_method"],
                raw_data=record,
            )
            transactions.append(tx)

        logger.info(f"Ingested {len(transactions)} transactions from Paynow")
        return transactions

    def parse_bank_statement(self, file_path: str) -> List[Transaction]:
        """
        Parse a bank statement file (CSV or PDF) into Transaction objects.

        Args:
            file_path: Path to the bank statement file.

        Returns:
            List of normalized Transaction objects.
        """
        logger.info(f"Parsing bank statement: {file_path}")

        if file_path.lower().endswith(".csv"):
            return self._parse_bank_csv(file_path)
        elif file_path.lower().endswith(".pdf"):
            return self._parse_bank_pdf(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_path}. Expected .csv or .pdf")

    def _parse_bank_csv(self, file_path: str) -> List[Transaction]:
        """Parse a CSV bank statement using pandas."""
        try:
            df = pd.read_csv(file_path)
            logger.info(f"Read CSV with {len(df)} rows, columns: {list(df.columns)}")
        except Exception as e:
            logger.error(f"Failed to read CSV file {file_path}: {e}")
            raise

        column_map = self._detect_column_mapping(df.columns.tolist())
        records = self._dataframe_to_transactions(df, column_map, source="bank")
        return self.normalize_data(records)

    def _parse_bank_pdf(self, file_path: str) -> List[Transaction]:
        """Parse a PDF bank statement using pdfplumber."""
        try:
            import pdfplumber
        except ImportError:
            logger.error("pdfplumber is not installed. Install with: pip install pdfplumber")
            raise

        transactions = []
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    tables = page.extract_tables()
                    for table in tables:
                        if not table or len(table) < 2:
                            continue
                        # First row is assumed to be headers
                        headers = [str(h).strip().lower() for h in table[0] if h]
                        column_map = self._detect_column_mapping(headers)
                        for row in table[1:]:
                            if not any(row):
                                continue
                            row_dict = {}
                            for i, header in enumerate(headers):
                                if i < len(row):
                                    row_dict[header] = row[i]
                            tx = self._row_to_transaction(row_dict, column_map, source="bank")
                            if tx:
                                transactions.append(tx)
            logger.info(f"Extracted {len(transactions)} transactions from PDF")
        except Exception as e:
            logger.error(f"Failed to parse PDF {file_path}: {e}")
            raise

        return self.normalize_data(transactions)

    def parse_merchant_records(self, file_path: str) -> List[Transaction]:
        """
        Parse merchant CSV records into normalized Transaction objects.

        Args:
            file_path: Path to the merchant records CSV file.

        Returns:
            List of normalized Transaction objects.
        """
        logger.info(f"Parsing merchant records: {file_path}")

        try:
            df = pd.read_csv(file_path)
            logger.info(f"Read merchant CSV with {len(df)} rows")
        except Exception as e:
            logger.error(f"Failed to read merchant CSV {file_path}: {e}")
            raise

        column_map = self._detect_column_mapping(df.columns.tolist())
        records = self._dataframe_to_transactions(df, column_map, source="merchant")
        return self.normalize_data(records)

    def normalize_data(self, records: List[Transaction]) -> List[Transaction]:
        """
        Standardize dates, amounts, and names across all transaction records
        for consistent comparison.

        Args:
            records: List of Transaction objects to normalize.

        Returns:
            List of normalized Transaction objects.
        """
        logger.info(f"Normalizing {len(records)} transaction records")

        normalized = []
        for tx in records:
            # Normalize the payer name: strip, lowercase, collapse whitespace
            clean_name = " ".join(tx.payer_name.strip().lower().split())
            # Title-case for display
            clean_name = clean_name.title()

            # Normalize amount: round to 2 decimal places
            clean_amount = round(float(tx.amount), 2)

            # Normalize the reference: strip and uppercase
            clean_ref = tx.reference.strip().upper() if tx.reference else ""

            # Ensure timestamp is properly parsed
            if isinstance(tx.timestamp, str):
                try:
                    parsed_ts = datetime.fromisoformat(tx.timestamp)
                except ValueError:
                    # Try common date formats
                    for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y-%m-%d %H:%M:%S", "%d-%m-%Y"]:
                        try:
                            parsed_ts = datetime.strptime(tx.timestamp, fmt)
                            break
                        except ValueError:
                            continue
                    else:
                        logger.warning(f"Could not parse date '{tx.timestamp}' for tx {tx.id}")
                        parsed_ts = tx.timestamp
            else:
                parsed_ts = tx.timestamp

            normalized_tx = tx.model_copy(update={
                "payer_name": clean_name,
                "amount": clean_amount,
                "reference": clean_ref,
                "timestamp": parsed_ts,
            })
            normalized.append(normalized_tx)

        logger.info(f"Normalization complete for {len(normalized)} records")
        return normalized

    def _detect_column_mapping(self, columns: List[str]) -> Dict[str, str]:
        """
        Auto-detect which CSV/PDF columns map to Transaction fields
        based on common naming conventions.
        """
        col_lower = [c.strip().lower() for c in columns]
        mapping = {}

        id_candidates = ["transaction_id", "id", "txn_id", "trans_id", "ref_no"]
        for candidate in id_candidates:
            if candidate in col_lower:
                mapping["id"] = columns[col_lower.index(candidate)]
                break

        amount_candidates = ["amount", "total", "value", "debit", "credit"]
        for candidate in amount_candidates:
            if candidate in col_lower:
                mapping["amount"] = columns[col_lower.index(candidate)]
                break

        date_candidates = ["date", "timestamp", "time", "transaction_date", "trans_date", "posted_date"]
        for candidate in date_candidates:
            if candidate in col_lower:
                mapping["date"] = columns[col_lower.index(candidate)]
                break

        name_candidates = ["name", "payer", "payer_name", "customer", "customer_name", "description"]
        for candidate in name_candidates:
            if candidate in col_lower:
                mapping["name"] = columns[col_lower.index(candidate)]
                break

        ref_candidates = ["reference", "ref", "memo", "narration", "description"]
        for candidate in ref_candidates:
            if candidate in col_lower and "name" not in mapping.get(candidate, ""):
                mapping["reference"] = columns[col_lower.index(candidate)]
                break

        status_candidates = ["status", "state", "transaction_status"]
        for candidate in status_candidates:
            if candidate in col_lower:
                mapping["status"] = columns[col_lower.index(candidate)]
                break

        currency_candidates = ["currency", "ccy", "curr"]
        for candidate in currency_candidates:
            if candidate in col_lower:
                mapping["currency"] = columns[col_lower.index(candidate)]
                break

        method_candidates = ["payment_method", "method", "channel", "type"]
        for candidate in method_candidates:
            if candidate in col_lower:
                mapping["payment_method"] = columns[col_lower.index(candidate)]
                break

        logger.debug(f"Detected column mapping: {mapping}")
        return mapping

    def _dataframe_to_transactions(
        self, df: pd.DataFrame, column_map: Dict[str, str], source: str
    ) -> List[Transaction]:
        """Convert a pandas DataFrame to a list of Transaction objects."""
        transactions = []
        for idx, row in df.iterrows():
            tx = self._row_to_transaction(row.to_dict(), column_map, source, idx)
            if tx:
                transactions.append(tx)
        return transactions

    def _row_to_transaction(
        self,
        row: Dict[str, Any],
        column_map: Dict[str, str],
        source: str,
        row_idx: Optional[int] = None,
    ) -> Optional[Transaction]:
        """Convert a single row dict into a Transaction object."""
        try:
            tx_id = str(row.get(column_map.get("id", ""), f"{source.upper()}-{row_idx or 0}"))
            amount_raw = row.get(column_map.get("amount", ""), 0)
            date_raw = row.get(column_map.get("date", ""), datetime.utcnow().isoformat())
            name_raw = str(row.get(column_map.get("name", ""), "Unknown"))
            ref_raw = str(row.get(column_map.get("reference", ""), ""))
            status_raw = str(row.get(column_map.get("status", ""), "completed")).lower()
            currency = str(row.get(column_map.get("currency", ""), "USD"))
            method = str(row.get(column_map.get("payment_method", ""), "unknown"))

            # Parse amount
            if isinstance(amount_raw, str):
                amount_raw = amount_raw.replace(",", "").replace("$", "").replace(" ", "")
            amount = float(amount_raw)

            # Parse date
            if isinstance(date_raw, str):
                for fmt in [
                    "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d",
                    "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%d %b %Y",
                ]:
                    try:
                        parsed_date = datetime.strptime(date_raw.strip(), fmt)
                        break
                    except ValueError:
                        continue
                else:
                    parsed_date = datetime.utcnow()
            else:
                parsed_date = datetime.utcnow()

            # Map status string to enum
            status_map = {
                "completed": TransactionStatus.COMPLETED,
                "success": TransactionStatus.COMPLETED,
                "paid": TransactionStatus.COMPLETED,
                "failed": TransactionStatus.FAILED,
                "error": TransactionStatus.FAILED,
                "pending": TransactionStatus.PENDING,
                "reversed": TransactionStatus.REVERSED,
                "disputed": TransactionStatus.DISPUTED,
            }
            status = status_map.get(status_raw, TransactionStatus.PENDING)

            return Transaction(
                id=tx_id,
                merchant_id=row.get("merchant_id", "UNKNOWN"),
                amount=amount,
                currency=currency,
                timestamp=parsed_date,
                source=source,
                status=status,
                reference=ref_raw,
                payer_name=name_raw,
                payment_method=method,
                raw_data=row,
            )
        except Exception as e:
            logger.warning(f"Failed to parse row {row_idx}: {e}")
            return None
