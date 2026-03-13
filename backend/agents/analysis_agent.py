"""
RootCauseAnalysisAgent — Analyzes unmatched and partially matched transactions
to determine the root cause of discrepancies.
"""

import logging
import uuid
from datetime import timedelta
from typing import Any, Dict, List, Optional

from backend.models.schemas import (
    Discrepancy,
    DiscrepancyType,
    MatchResult,
    MatchType,
    Severity,
    Transaction,
)

logger = logging.getLogger(__name__)


class RootCauseAnalysisAgent:
    """
    Agent that investigates unmatched and partial-match transactions to identify
    root causes: timing issues, amount mismatches, duplicates, and missing records.
    """

    # Thresholds for timing analysis
    NETWORK_TIMEOUT_THRESHOLD_HOURS = 4
    PROCESSING_DELAY_THRESHOLD_HOURS = 24
    SETTLEMENT_DELAY_THRESHOLD_HOURS = 72

    # Thresholds for amount analysis
    ROUNDING_TOLERANCE = 0.05
    PARTIAL_PAYMENT_RATIO = 0.5

    # Thresholds for duplicate detection
    DUPLICATE_TIME_WINDOW_HOURS = 24
    DUPLICATE_AMOUNT_TOLERANCE = 0.01

    def analyze_discrepancies(
        self,
        unmatched: List[MatchResult],
        partial_matches: List[MatchResult],
    ) -> List[Discrepancy]:
        """
        Analyze unmatched and partially matched transactions to determine
        the probable cause of each discrepancy.

        Args:
            unmatched: List of MatchResult with match_type == UNMATCHED.
            partial_matches: List of MatchResult with match_type == PARTIAL.

        Returns:
            List of annotated Discrepancy objects with probable causes.
        """
        logger.info(
            f"Analyzing discrepancies: {len(unmatched)} unmatched, "
            f"{len(partial_matches)} partial matches"
        )

        discrepancies: List[Discrepancy] = []

        # Analyze partial matches — these have a counterpart but don't fully match
        for match in partial_matches:
            if match.transaction_b is None:
                continue

            disc = self._analyze_partial_match(match)
            if disc:
                discrepancies.append(disc)

        # Analyze completely unmatched transactions
        all_unmatched_txns = [m.transaction_a for m in unmatched]

        # Check for duplicates among unmatched transactions
        duplicate_discrepancies = self._detect_duplicate_payments(all_unmatched_txns)
        discrepancies.extend(duplicate_discrepancies)

        # For remaining unmatched (non-duplicates), create missing record discrepancies
        duplicate_tx_ids = set()
        for d in duplicate_discrepancies:
            duplicate_tx_ids.update(d.transaction_ids)

        for match in unmatched:
            tx = match.transaction_a
            if tx.id in duplicate_tx_ids:
                continue

            disc = Discrepancy(
                id=f"DISC-{uuid.uuid4().hex[:8].upper()}",
                transaction_ids=[tx.id],
                type=DiscrepancyType.MISSING,
                severity=self._assess_severity_for_amount(tx.amount),
                root_cause=(
                    f"Transaction {tx.id} from {tx.source} has no corresponding "
                    f"record in the other source. Possible causes: transaction not "
                    f"processed, record not yet settled, or data entry omission."
                ),
                suggested_action=(
                    f"Verify with {'bank' if tx.source == 'paynow' else 'payment gateway'} "
                    f"whether transaction {tx.reference} was processed. "
                    f"Check settlement cycle timing."
                ),
            )
            discrepancies.append(disc)

        logger.info(f"Analysis complete: {len(discrepancies)} discrepancies identified")
        return discrepancies

    def _analyze_partial_match(self, match: MatchResult) -> Optional[Discrepancy]:
        """Analyze a partial match to determine the specific discrepancy cause."""
        tx_a = match.transaction_a
        tx_b = match.transaction_b
        details = match.discrepancy_details or {}

        # Check for timing issues first
        timing_result = self._detect_timing_issues(tx_a, tx_b)
        if timing_result:
            return Discrepancy(
                id=f"DISC-{uuid.uuid4().hex[:8].upper()}",
                transaction_ids=[tx_a.id, tx_b.id],
                type=DiscrepancyType.TIMING,
                severity=timing_result["severity"],
                root_cause=timing_result["cause"],
                suggested_action=timing_result["action"],
            )

        # Check for amount issues
        amount_result = self._detect_amount_issues(tx_a, tx_b)
        if amount_result:
            return Discrepancy(
                id=f"DISC-{uuid.uuid4().hex[:8].upper()}",
                transaction_ids=[tx_a.id, tx_b.id],
                type=DiscrepancyType.AMOUNT_MISMATCH,
                severity=amount_result["severity"],
                root_cause=amount_result["cause"],
                suggested_action=amount_result["action"],
            )

        # Generic partial match discrepancy
        return Discrepancy(
            id=f"DISC-{uuid.uuid4().hex[:8].upper()}",
            transaction_ids=[tx_a.id, tx_b.id],
            type=DiscrepancyType.MISSING,
            severity=Severity.MEDIUM,
            root_cause=(
                f"Partial match between {tx_a.id} and {tx_b.id} with confidence "
                f"{match.confidence_score}%. Multiple minor differences detected."
            ),
            suggested_action="Manual review required. Compare original records side by side.",
        )

    def _detect_timing_issues(
        self, tx_a: Transaction, tx_b: Transaction
    ) -> Optional[Dict[str, Any]]:
        """
        Check for timing-related discrepancies: network timeouts, processing
        delays, and settlement lag.

        Args:
            tx_a: First transaction.
            tx_b: Second transaction (from different source).

        Returns:
            Dict with cause, severity, and action if a timing issue is detected,
            or None if timestamps are within acceptable range.
        """
        time_diff = abs((tx_a.timestamp - tx_b.timestamp).total_seconds())
        hours_diff = time_diff / 3600

        if hours_diff <= 1:
            return None  # Within normal processing time

        if hours_diff <= self.NETWORK_TIMEOUT_THRESHOLD_HOURS:
            return {
                "cause": (
                    f"Network timeout suspected: {hours_diff:.1f} hour gap between "
                    f"{tx_a.source} ({tx_a.timestamp.isoformat()}) and "
                    f"{tx_b.source} ({tx_b.timestamp.isoformat()}). "
                    f"Mobile money transactions in Zimbabwe often experience "
                    f"intermittent network delays."
                ),
                "severity": Severity.LOW,
                "action": (
                    "No action required if amounts match. "
                    "Flag for monitoring if pattern recurs for same merchant."
                ),
            }
        elif hours_diff <= self.PROCESSING_DELAY_THRESHOLD_HOURS:
            return {
                "cause": (
                    f"Processing delay detected: {hours_diff:.1f} hour gap. "
                    f"This may indicate batch processing delays at the bank or "
                    f"payment gateway queueing during high-traffic periods."
                ),
                "severity": Severity.MEDIUM,
                "action": (
                    "Verify bank settlement cycle. If delay exceeds SLA, "
                    "raise with payment processor support."
                ),
            }
        elif hours_diff <= self.SETTLEMENT_DELAY_THRESHOLD_HOURS:
            return {
                "cause": (
                    f"Settlement delay: {hours_diff:.1f} hours between transaction "
                    f"initiation and bank record. Cross-bank settlements in Zimbabwe "
                    f"can take 1-3 business days."
                ),
                "severity": Severity.MEDIUM,
                "action": (
                    "Check if transaction falls on a weekend or public holiday. "
                    "Verify with bank if settlement batch was delayed."
                ),
            }
        else:
            return {
                "cause": (
                    f"Abnormal delay: {hours_diff:.1f} hours ({hours_diff / 24:.1f} days). "
                    f"This exceeds normal settlement windows and may indicate "
                    f"a stuck transaction or reconciliation error."
                ),
                "severity": Severity.HIGH,
                "action": (
                    "Escalate to payment processor immediately. "
                    "Request transaction trace and settlement confirmation."
                ),
            }

    def _detect_amount_issues(
        self, tx_a: Transaction, tx_b: Transaction
    ) -> Optional[Dict[str, Any]]:
        """
        Detect amount-related discrepancies: rounding errors, partial payments,
        and potential currency conversion differences.

        Args:
            tx_a: First transaction.
            tx_b: Second transaction.

        Returns:
            Dict with cause, severity, and action if an amount issue is detected,
            or None if amounts match within tolerance.
        """
        amount_diff = abs(tx_a.amount - tx_b.amount)

        if amount_diff <= 0.01:
            return None  # Exact or negligible difference

        # Rounding issue
        if amount_diff <= self.ROUNDING_TOLERANCE:
            return {
                "cause": (
                    f"Rounding discrepancy: {tx_a.source} records "
                    f"${tx_a.amount:.2f} but {tx_b.source} records "
                    f"${tx_b.amount:.2f} (difference: ${amount_diff:.2f}). "
                    f"Likely caused by floating-point rounding in different systems."
                ),
                "severity": Severity.LOW,
                "action": (
                    "Auto-reconcile. No financial impact. "
                    "Log for audit trail."
                ),
            }

        # Check for currency conversion
        if tx_a.currency != tx_b.currency:
            return {
                "cause": (
                    f"Currency mismatch: {tx_a.source} records {tx_a.currency} "
                    f"${tx_a.amount:.2f} while {tx_b.source} records {tx_b.currency} "
                    f"${tx_b.amount:.2f}. Exchange rate difference suspected."
                ),
                "severity": Severity.MEDIUM,
                "action": (
                    "Verify exchange rate applied at time of transaction. "
                    "Compare against RBZ published rates for the date."
                ),
            }

        # Partial payment
        smaller = min(tx_a.amount, tx_b.amount)
        larger = max(tx_a.amount, tx_b.amount)
        ratio = smaller / larger if larger > 0 else 0

        if ratio >= self.PARTIAL_PAYMENT_RATIO and amount_diff > self.ROUNDING_TOLERANCE:
            return {
                "cause": (
                    f"Possible partial payment: {tx_a.source} shows "
                    f"${tx_a.amount:.2f} but {tx_b.source} shows "
                    f"${tx_b.amount:.2f}. The difference of ${amount_diff:.2f} "
                    f"may represent a fee deduction, tax, or split payment."
                ),
                "severity": Severity.MEDIUM,
                "action": (
                    "Check for associated fee or tax deductions. "
                    "Verify if merchant has split payment arrangements."
                ),
            }

        # Large amount discrepancy
        return {
            "cause": (
                f"Significant amount mismatch: {tx_a.source} records "
                f"${tx_a.amount:.2f} vs {tx_b.source} at ${tx_b.amount:.2f} "
                f"(difference: ${amount_diff:.2f}, {((amount_diff / larger) * 100):.1f}%). "
                f"This likely indicates a data entry error or fraudulent modification."
            ),
            "severity": Severity.HIGH,
            "action": (
                "Immediate investigation required. Pull original transaction "
                "receipts from both sources. Escalate if discrepancy exceeds $50."
            ),
        }

    def _detect_duplicate_payments(
        self, transactions: List[Transaction]
    ) -> List[Discrepancy]:
        """
        Find potential duplicate payments within a list of transactions by
        comparing amounts, payer names, and timestamps.

        Args:
            transactions: List of unmatched transactions to check for duplicates.

        Returns:
            List of Discrepancy objects for detected duplicates.
        """
        logger.info(f"Checking {len(transactions)} transactions for duplicates")
        duplicates: List[Discrepancy] = []
        checked_pairs: set = set()

        for i, tx_a in enumerate(transactions):
            for j, tx_b in enumerate(transactions):
                if i >= j:
                    continue

                pair_key = tuple(sorted([tx_a.id, tx_b.id]))
                if pair_key in checked_pairs:
                    continue
                checked_pairs.add(pair_key)

                # Check amount similarity
                amount_match = abs(tx_a.amount - tx_b.amount) <= self.DUPLICATE_AMOUNT_TOLERANCE

                # Check time proximity
                time_diff_hours = abs(
                    (tx_a.timestamp - tx_b.timestamp).total_seconds()
                ) / 3600
                time_match = time_diff_hours <= self.DUPLICATE_TIME_WINDOW_HOURS

                # Check name similarity
                name_a = tx_a.payer_name.lower().strip()
                name_b = tx_b.payer_name.lower().strip()
                name_match = name_a == name_b

                if amount_match and time_match and name_match:
                    disc = Discrepancy(
                        id=f"DISC-{uuid.uuid4().hex[:8].upper()}",
                        transaction_ids=[tx_a.id, tx_b.id],
                        type=DiscrepancyType.DUPLICATE,
                        severity=Severity.HIGH,
                        root_cause=(
                            f"Potential duplicate payment detected: {tx_a.id} and "
                            f"{tx_b.id} have the same amount (${tx_a.amount:.2f}), "
                            f"same payer ({tx_a.payer_name}), and occurred within "
                            f"{time_diff_hours:.1f} hours of each other. This may be "
                            f"caused by a retry after network timeout or user double-click."
                        ),
                        suggested_action=(
                            "Verify with payer whether both payments were intentional. "
                            "If duplicate confirmed, initiate refund for the second transaction. "
                            f"Contact: {tx_a.payer_name}"
                        ),
                    )
                    duplicates.append(disc)

        logger.info(f"Found {len(duplicates)} potential duplicate payment pairs")
        return duplicates

    def _assess_severity_for_amount(self, amount: float) -> Severity:
        """Determine severity based on transaction amount."""
        if amount >= 500:
            return Severity.CRITICAL
        elif amount >= 100:
            return Severity.HIGH
        elif amount >= 20:
            return Severity.MEDIUM
        else:
            return Severity.LOW
