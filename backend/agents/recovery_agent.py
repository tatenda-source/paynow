"""
RecoveryAgent — Attempts to recover failed transactions by retrying
through alternative payment rails with safety checks.
"""

import logging
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from backend.models.schemas import (
    RecoveryAttempt,
    RecoveryStatus,
    Transaction,
    TransactionStatus,
)
from backend.tools.payment_tools import retry_payment, log_retry

logger = logging.getLogger(__name__)


class RecoveryAgent:
    """
    Agent that attempts to recover failed transactions by selecting
    the best alternative payment rail and executing retries with
    appropriate safety checks.
    """

    # Historical success rates for each rail (mock data for demo)
    RAIL_SUCCESS_RATES: Dict[str, float] = {
        "ecocash": 0.85,
        "innbucks": 0.78,
        "card": 0.92,
        "bank_transfer": 0.95,
    }

    # Rail priority order (most preferred first based on speed + cost)
    RAIL_PRIORITY = ["ecocash", "innbucks", "card", "bank_transfer"]

    # Statuses that indicate intentional cancellation (do NOT retry)
    NON_RETRYABLE_STATUSES = {
        TransactionStatus.REVERSED,
        TransactionStatus.DISPUTED,
    }

    # Maximum retry attempts per transaction
    MAX_RETRIES = 3

    def __init__(self):
        self.retry_history: Dict[str, int] = {}

    def attempt_recovery(
        self, failed_transactions: List[Transaction]
    ) -> List[RecoveryAttempt]:
        """
        Iterate through failed transactions and attempt recovery via
        alternative payment rails.

        Args:
            failed_transactions: List of transactions with failed status.

        Returns:
            List of RecoveryAttempt results documenting each attempt.
        """
        logger.info(f"Starting recovery for {len(failed_transactions)} failed transactions")

        results: List[RecoveryAttempt] = []

        for tx in failed_transactions:
            # Safety check: should we retry this transaction?
            if not self._is_safe_to_retry(tx):
                attempt = RecoveryAttempt(
                    id=f"REC-{uuid.uuid4().hex[:8].upper()}",
                    original_transaction_id=tx.id,
                    channel_used="none",
                    status=RecoveryStatus.ESCALATED,
                    retry_count=self.retry_history.get(tx.id, 0),
                    timestamp=datetime.utcnow(),
                )
                results.append(attempt)
                logger.info(f"Skipping recovery for {tx.id}: not safe to retry")
                continue

            # Select the best rail for retry
            rail = self._select_rail(tx)
            if not rail:
                attempt = RecoveryAttempt(
                    id=f"REC-{uuid.uuid4().hex[:8].upper()}",
                    original_transaction_id=tx.id,
                    channel_used="none",
                    status=RecoveryStatus.FAILED,
                    retry_count=self.retry_history.get(tx.id, 0),
                    timestamp=datetime.utcnow(),
                )
                results.append(attempt)
                logger.warning(f"No suitable rail found for transaction {tx.id}")
                continue

            # Execute the retry
            attempt = self._execute_retry(tx, rail)
            results.append(attempt)

            # Log the attempt
            log_retry({
                "transaction_id": tx.id,
                "rail": rail,
                "status": attempt.status.value,
                "retry_count": attempt.retry_count,
                "timestamp": attempt.timestamp.isoformat(),
            })

        successful = sum(1 for r in results if r.status == RecoveryStatus.RECOVERED)
        failed = sum(1 for r in results if r.status == RecoveryStatus.FAILED)
        escalated = sum(1 for r in results if r.status == RecoveryStatus.ESCALATED)

        logger.info(
            f"Recovery complete: {successful} recovered, {failed} failed, "
            f"{escalated} escalated out of {len(results)} total"
        )

        return results

    def _select_rail(self, transaction: Transaction) -> Optional[str]:
        """
        Select the best payment rail for retrying the transaction based on
        historical success rates, avoiding the rail that originally failed.

        Args:
            transaction: The failed transaction to retry.

        Returns:
            Name of the selected rail, or None if no suitable rail is available.
        """
        original_rail = transaction.payment_method.lower()
        logger.debug(f"Selecting alternative rail for {transaction.id} (original: {original_rail})")

        # Filter out the rail that originally failed and sort by success rate
        candidate_rails = [
            rail for rail in self.RAIL_PRIORITY
            if rail != original_rail
        ]

        if not candidate_rails:
            # If the original rail is the only option, retry on same rail
            candidate_rails = [original_rail]

        # Sort by success rate descending
        candidate_rails.sort(
            key=lambda r: self.RAIL_SUCCESS_RATES.get(r, 0),
            reverse=True,
        )

        selected = candidate_rails[0] if candidate_rails else None
        logger.info(
            f"Selected rail '{selected}' for {transaction.id} "
            f"(success rate: {self.RAIL_SUCCESS_RATES.get(selected, 0):.0%})"
        )
        return selected

    def _execute_retry(self, transaction: Transaction, rail: str) -> RecoveryAttempt:
        """
        Execute a retry of the transaction via the specified payment rail.
        Uses the payment tools module for the actual retry call.

        Args:
            transaction: The transaction to retry.
            rail: The payment rail to use for the retry.

        Returns:
            RecoveryAttempt documenting the result.
        """
        # Track retry count
        retry_count = self.retry_history.get(transaction.id, 0) + 1
        self.retry_history[transaction.id] = retry_count

        logger.info(
            f"Executing retry #{retry_count} for {transaction.id} via {rail} "
            f"(amount: ${transaction.amount:.2f})"
        )

        try:
            result = retry_payment(
                transaction_id=transaction.id,
                rail=rail,
                amount=transaction.amount,
            )

            if result.get("success"):
                return RecoveryAttempt(
                    id=f"REC-{uuid.uuid4().hex[:8].upper()}",
                    original_transaction_id=transaction.id,
                    channel_used=rail,
                    status=RecoveryStatus.RECOVERED,
                    retry_count=retry_count,
                    timestamp=datetime.utcnow(),
                )
            else:
                return RecoveryAttempt(
                    id=f"REC-{uuid.uuid4().hex[:8].upper()}",
                    original_transaction_id=transaction.id,
                    channel_used=rail,
                    status=RecoveryStatus.FAILED,
                    retry_count=retry_count,
                    timestamp=datetime.utcnow(),
                )

        except Exception as e:
            logger.error(f"Retry failed for {transaction.id} via {rail}: {e}")
            return RecoveryAttempt(
                id=f"REC-{uuid.uuid4().hex[:8].upper()}",
                original_transaction_id=transaction.id,
                channel_used=rail,
                status=RecoveryStatus.FAILED,
                retry_count=retry_count,
                timestamp=datetime.utcnow(),
            )

    def _is_safe_to_retry(self, transaction: Transaction) -> bool:
        """
        Determine whether a transaction is safe to retry. Transactions that
        were intentionally canceled, reversed, or disputed should NOT be retried.

        Args:
            transaction: The transaction to evaluate.

        Returns:
            True if safe to retry, False otherwise.
        """
        # Check if transaction was intentionally canceled
        if transaction.status in self.NON_RETRYABLE_STATUSES:
            logger.info(
                f"Transaction {transaction.id} has status {transaction.status.value} — "
                f"not safe to retry (intentional cancellation)"
            )
            return False

        # Check retry limit
        current_retries = self.retry_history.get(transaction.id, 0)
        if current_retries >= self.MAX_RETRIES:
            logger.info(
                f"Transaction {transaction.id} has reached max retries "
                f"({current_retries}/{self.MAX_RETRIES})"
            )
            return False

        # Check if transaction is too old (older than 7 days)
        age_hours = (datetime.utcnow() - transaction.timestamp).total_seconds() / 3600
        if age_hours > 168:  # 7 days
            logger.info(
                f"Transaction {transaction.id} is {age_hours / 24:.1f} days old — "
                f"too old to retry safely"
            )
            return False

        # Only retry failed transactions
        if transaction.status != TransactionStatus.FAILED:
            logger.info(
                f"Transaction {transaction.id} has status {transaction.status.value} — "
                f"only FAILED transactions are retryable"
            )
            return False

        return True
