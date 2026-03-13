"""
FuzzyMatchingAgent — Cross-matches transactions from two sources using
fuzzy string matching, amount tolerance, and timestamp proximity.
"""

import logging
from datetime import timedelta
from typing import Any, Dict, List, Optional, Tuple

from fuzzywuzzy import fuzz

from backend.models.schemas import MatchResult, MatchType, Transaction

logger = logging.getLogger(__name__)


class FuzzyMatchingAgent:
    """
    Agent that performs intelligent matching of transactions across two data
    sources using a combination of exact and fuzzy matching techniques.
    """

    def __init__(
        self,
        amount_tolerance: float = 0.50,
        time_window_hours: int = 48,
        name_weight: float = 0.35,
        amount_weight: float = 0.35,
        time_weight: float = 0.15,
        reference_weight: float = 0.15,
    ):
        """
        Args:
            amount_tolerance: Maximum absolute difference in amounts to consider a match.
            time_window_hours: Maximum hours apart for timestamp proximity matching.
            name_weight: Weight for payer name similarity in composite score.
            amount_weight: Weight for amount similarity in composite score.
            time_weight: Weight for timestamp proximity in composite score.
            reference_weight: Weight for reference similarity in composite score.
        """
        self.amount_tolerance = amount_tolerance
        self.time_window_hours = time_window_hours
        self.name_weight = name_weight
        self.amount_weight = amount_weight
        self.time_weight = time_weight
        self.reference_weight = reference_weight

    def match_transactions(
        self, source_a: List[Transaction], source_b: List[Transaction]
    ) -> List[MatchResult]:
        """
        Cross-match transactions from two sources. Each transaction in source_a
        is compared to all transactions in source_b to find the best match.

        Args:
            source_a: Primary transaction list (e.g., Paynow records).
            source_b: Secondary transaction list (e.g., bank statements).

        Returns:
            List of MatchResult objects with confidence scores and classifications.
        """
        logger.info(
            f"Starting transaction matching: {len(source_a)} (source A) "
            f"vs {len(source_b)} (source B)"
        )

        results: List[MatchResult] = []
        matched_b_ids: set = set()

        for tx_a in source_a:
            best_match: Optional[Transaction] = None
            best_score: float = 0.0
            best_details: Dict[str, Any] = {}

            for tx_b in source_b:
                if tx_b.id in matched_b_ids:
                    continue

                score, details = self._calculate_similarity(tx_a, tx_b)

                if score > best_score:
                    best_score = score
                    best_match = tx_b
                    best_details = details

            match_type = self._classify_match(best_score)

            if match_type != MatchType.UNMATCHED and best_match is not None:
                matched_b_ids.add(best_match.id)
                result = MatchResult(
                    transaction_a=tx_a,
                    transaction_b=best_match,
                    confidence_score=round(best_score, 2),
                    match_type=match_type,
                    discrepancy_details=best_details,
                )
            else:
                result = MatchResult(
                    transaction_a=tx_a,
                    transaction_b=None,
                    confidence_score=round(best_score, 2),
                    match_type=MatchType.UNMATCHED,
                    discrepancy_details={"reason": "No suitable match found in source B"},
                )

            results.append(result)
            logger.debug(
                f"TX {tx_a.id} -> {best_match.id if best_match and match_type != MatchType.UNMATCHED else 'UNMATCHED'} "
                f"(score: {best_score:.1f}, type: {match_type.value})"
            )

        # Also find unmatched entries in source_b
        for tx_b in source_b:
            if tx_b.id not in matched_b_ids:
                result = MatchResult(
                    transaction_a=tx_b,
                    transaction_b=None,
                    confidence_score=0.0,
                    match_type=MatchType.UNMATCHED,
                    discrepancy_details={
                        "reason": "Transaction exists in source B but not matched in source A"
                    },
                )
                results.append(result)

        matched_count = sum(1 for r in results if r.match_type != MatchType.UNMATCHED)
        logger.info(
            f"Matching complete: {matched_count} matched, "
            f"{len(results) - matched_count} unmatched out of {len(results)} total"
        )

        return results

    def _calculate_similarity(
        self, tx_a: Transaction, tx_b: Transaction
    ) -> Tuple[float, Dict[str, Any]]:
        """
        Calculate a composite similarity score between two transactions using
        weighted fuzzy matching on name, amount proximity, timestamp closeness,
        and reference similarity.

        Args:
            tx_a: First transaction.
            tx_b: Second transaction.

        Returns:
            Tuple of (composite score 0-100, detail breakdown dict).
        """
        details: Dict[str, Any] = {}

        # --- Name similarity (fuzzywuzzy) ---
        name_score = fuzz.token_sort_ratio(
            tx_a.payer_name.lower(), tx_b.payer_name.lower()
        )
        details["name_score"] = name_score
        details["name_a"] = tx_a.payer_name
        details["name_b"] = tx_b.payer_name

        # --- Amount similarity ---
        amount_diff = abs(tx_a.amount - tx_b.amount)
        if amount_diff == 0:
            amount_score = 100.0
        elif amount_diff <= self.amount_tolerance:
            amount_score = 95.0 - (amount_diff / self.amount_tolerance) * 10
        elif amount_diff <= self.amount_tolerance * 5:
            amount_score = 70.0 - (amount_diff / (self.amount_tolerance * 5)) * 30
        else:
            amount_score = max(0, 40.0 - amount_diff)

        details["amount_score"] = round(amount_score, 2)
        details["amount_diff"] = round(amount_diff, 2)
        details["amount_a"] = tx_a.amount
        details["amount_b"] = tx_b.amount

        # --- Timestamp proximity ---
        time_diff = abs((tx_a.timestamp - tx_b.timestamp).total_seconds())
        time_window_seconds = self.time_window_hours * 3600

        if time_diff == 0:
            time_score = 100.0
        elif time_diff <= 3600:  # Within 1 hour
            time_score = 95.0
        elif time_diff <= time_window_seconds:
            # Linear decay from 90 down to 50 over the time window
            ratio = time_diff / time_window_seconds
            time_score = 90.0 - (ratio * 40.0)
        else:
            time_score = max(0, 30.0 - (time_diff / time_window_seconds) * 10)

        details["time_score"] = round(time_score, 2)
        details["time_diff_hours"] = round(time_diff / 3600, 2)

        # --- Reference similarity ---
        if tx_a.reference and tx_b.reference:
            ref_score = fuzz.ratio(
                tx_a.reference.upper().strip(),
                tx_b.reference.upper().strip(),
            )
        elif not tx_a.reference and not tx_b.reference:
            ref_score = 50.0  # Both empty, neutral
        else:
            ref_score = 0.0

        details["reference_score"] = ref_score

        # --- Composite weighted score ---
        composite = (
            name_score * self.name_weight
            + amount_score * self.amount_weight
            + time_score * self.time_weight
            + ref_score * self.reference_weight
        )

        details["composite_score"] = round(composite, 2)
        details["weights"] = {
            "name": self.name_weight,
            "amount": self.amount_weight,
            "time": self.time_weight,
            "reference": self.reference_weight,
        }

        return composite, details

    def _classify_match(self, score: float) -> MatchType:
        """
        Classify the match confidence level based on the composite score.

        Args:
            score: Composite similarity score (0-100).

        Returns:
            MatchType enum value.
        """
        if score > 95:
            return MatchType.EXACT
        elif score > 85:
            return MatchType.FUZZY
        elif score > 70:
            return MatchType.PARTIAL
        else:
            return MatchType.UNMATCHED
