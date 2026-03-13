"""
Payment Tools — Standalone functions for interacting with payment gateways.
Includes mock API calls for Paynow transaction fetching and payment retries.
"""

import logging
import random
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Simulated success rates per rail for retry_payment
RAIL_SUCCESS_PROBABILITY: Dict[str, float] = {
    "ecocash": 0.75,
    "innbucks": 0.70,
    "card": 0.85,
    "bank_transfer": 0.90,
}


def fetch_paynow_transactions(
    api_url: str,
    api_key: str,
    merchant_id: str,
    start_date: str,
    end_date: str,
) -> List[Dict[str, Any]]:
    """
    Fetch transactions from the Paynow API for a given merchant and date range.
    Currently mocked — returns realistic sample transaction data.

    Args:
        api_url: The Paynow API endpoint URL.
        api_key: API authentication key.
        merchant_id: The merchant ID to fetch transactions for.
        start_date: Start of the date range (ISO format).
        end_date: End of the date range (ISO format).

    Returns:
        List of transaction dicts matching the Paynow API response format.
    """
    logger.info(
        f"Fetching Paynow transactions for merchant {merchant_id} "
        f"from {start_date} to {end_date}"
    )

    # Mock API response — simulates what Paynow would return
    mock_transactions = [
        {
            "id": "PN-20260301-001",
            "merchant_id": merchant_id,
            "amount": 25.00,
            "currency": "USD",
            "timestamp": "2026-03-01T10:30:00Z",
            "source": "paynow",
            "status": "completed",
            "reference": "INV-2026-0301",
            "payer_name": "John Moyo",
            "payer_phone": "+263771234567",
            "payment_method": "ecocash",
            "gateway_reference": "ECOCASH-TXN-98765",
        },
        {
            "id": "PN-20260301-002",
            "merchant_id": merchant_id,
            "amount": 150.50,
            "currency": "USD",
            "timestamp": "2026-03-01T11:15:00Z",
            "source": "paynow",
            "status": "completed",
            "reference": "INV-2026-0302",
            "payer_name": "Tafadzwa Ncube",
            "payer_phone": "+263772345678",
            "payment_method": "innbucks",
            "gateway_reference": "INNBUCKS-TXN-54321",
        },
        {
            "id": "PN-20260301-003",
            "merchant_id": merchant_id,
            "amount": 42.75,
            "currency": "USD",
            "timestamp": "2026-03-01T14:00:00Z",
            "source": "paynow",
            "status": "failed",
            "reference": "INV-2026-0303",
            "payer_name": "Rumbidzai Chikwanha",
            "payer_phone": "+263773456789",
            "payment_method": "ecocash",
            "gateway_reference": None,
            "failure_reason": "Network timeout during processing",
        },
        {
            "id": "PN-20260302-001",
            "merchant_id": merchant_id,
            "amount": 89.99,
            "currency": "USD",
            "timestamp": "2026-03-02T09:45:00Z",
            "source": "paynow",
            "status": "completed",
            "reference": "INV-2026-0304",
            "payer_name": "Blessing Mutasa",
            "payer_phone": "+263774567890",
            "payment_method": "card",
            "gateway_reference": "VISA-TXN-11223",
        },
        {
            "id": "PN-20260302-002",
            "merchant_id": merchant_id,
            "amount": 25.00,
            "currency": "USD",
            "timestamp": "2026-03-02T16:20:00Z",
            "source": "paynow",
            "status": "completed",
            "reference": "INV-2026-0305",
            "payer_name": "John Moyo",
            "payer_phone": "+263771234567",
            "payment_method": "ecocash",
            "gateway_reference": "ECOCASH-TXN-98770",
        },
        {
            "id": "PN-20260303-001",
            "merchant_id": merchant_id,
            "amount": 310.00,
            "currency": "USD",
            "timestamp": "2026-03-03T08:10:00Z",
            "source": "paynow",
            "status": "failed",
            "reference": "INV-2026-0306",
            "payer_name": "Tendai Chirume",
            "payer_phone": "+263775678901",
            "payment_method": "innbucks",
            "gateway_reference": None,
            "failure_reason": "Insufficient funds in mobile wallet",
        },
    ]

    logger.info(f"Paynow API returned {len(mock_transactions)} transactions")
    return mock_transactions


def retry_payment(
    transaction_id: str,
    rail: str,
    amount: float,
) -> Dict[str, Any]:
    """
    Attempt to retry a failed payment through the specified payment rail.
    Uses randomized success/failure to simulate real-world behavior.

    Args:
        transaction_id: Original transaction ID to retry.
        rail: Payment rail to use (ecocash, innbucks, card, bank_transfer).
        amount: Payment amount to process.

    Returns:
        Dict with retry result including success status and new transaction ID.
    """
    logger.info(
        f"Retrying payment {transaction_id} via {rail} "
        f"for amount ${amount:.2f}"
    )

    # Simulate processing delay consideration
    success_probability = RAIL_SUCCESS_PROBABILITY.get(rail, 0.5)
    is_success = random.random() < success_probability

    if is_success:
        new_txn_id = f"RETRY-{rail.upper()}-{uuid.uuid4().hex[:8].upper()}"
        result = {
            "success": True,
            "original_transaction_id": transaction_id,
            "new_transaction_id": new_txn_id,
            "rail": rail,
            "amount": amount,
            "status": "completed",
            "message": f"Payment successfully retried via {rail}",
            "timestamp": datetime.utcnow().isoformat(),
        }
        logger.info(f"Retry successful: {transaction_id} -> {new_txn_id} via {rail}")
    else:
        failure_reasons = {
            "ecocash": "EcoCash gateway timeout — mobile network congestion",
            "innbucks": "InnBucks service temporarily unavailable",
            "card": "Card processor declined — daily limit exceeded",
            "bank_transfer": "Bank system offline for maintenance",
        }
        reason = failure_reasons.get(rail, "Unknown gateway error")
        result = {
            "success": False,
            "original_transaction_id": transaction_id,
            "new_transaction_id": None,
            "rail": rail,
            "amount": amount,
            "status": "failed",
            "message": reason,
            "timestamp": datetime.utcnow().isoformat(),
        }
        logger.warning(f"Retry failed: {transaction_id} via {rail} — {reason}")

    return result


def log_retry(attempt: Dict[str, Any]) -> None:
    """
    Log a retry attempt to console with structured formatting.

    Args:
        attempt: Dict containing retry attempt details.
    """
    status = attempt.get("status", "unknown")
    tx_id = attempt.get("transaction_id", "N/A")
    rail = attempt.get("rail", "N/A")
    retry_count = attempt.get("retry_count", 0)
    timestamp = attempt.get("timestamp", "N/A")

    log_line = (
        f"[RETRY LOG] Transaction: {tx_id} | Rail: {rail} | "
        f"Status: {status} | Attempt: #{retry_count} | Time: {timestamp}"
    )

    if status in ("recovered", "success", "completed"):
        logger.info(log_line)
    elif status in ("failed", "error"):
        logger.warning(log_line)
    else:
        logger.info(log_line)
