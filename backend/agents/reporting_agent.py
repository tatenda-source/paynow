"""
ReportingAgent — Compiles the final reconciliation report combining
outputs from all agents into a comprehensive summary.
"""

import logging
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from backend.models.schemas import (
    Discrepancy,
    DisputeEmail,
    MatchResult,
    MatchType,
    ReconciliationReport,
    RecoveryAttempt,
    RecoveryStatus,
    Severity,
)

logger = logging.getLogger(__name__)


class ReportingAgent:
    """
    Agent that compiles all reconciliation outputs into a final,
    comprehensive ReconciliationReport.
    """

    def generate_report(
        self,
        merchant_id: str,
        period: str,
        matches: List[MatchResult],
        discrepancies: List[Discrepancy],
        recoveries: List[RecoveryAttempt],
        disputes: List[DisputeEmail],
    ) -> ReconciliationReport:
        """
        Compile the final reconciliation report from all agent outputs.

        Args:
            merchant_id: The merchant identifier.
            period: Reconciliation period (e.g., '2026-03-01 to 2026-03-31').
            matches: Results from the FuzzyMatchingAgent.
            discrepancies: Results from the RootCauseAnalysisAgent.
            recoveries: Results from the RecoveryAgent.
            disputes: Results from the DisputeDraftingAgent.

        Returns:
            A comprehensive ReconciliationReport object.
        """
        logger.info(f"Generating reconciliation report for merchant {merchant_id}, period: {period}")

        metrics = self._calculate_metrics(matches, discrepancies, recoveries, disputes)
        details = self._format_details(matches, discrepancies, recoveries, disputes)

        summary = self._generate_summary(merchant_id, period, metrics)

        report = ReconciliationReport(
            merchant_id=merchant_id,
            period=period,
            total_transactions=metrics["total_transactions"],
            matched_count=metrics["matched_count"],
            discrepancy_count=metrics["discrepancy_count"],
            recovery_count=metrics["recovery_count"],
            summary=summary,
            details=details,
        )

        logger.info(
            f"Report generated: {metrics['total_transactions']} transactions, "
            f"{metrics['matched_count']} matched, {metrics['discrepancy_count']} discrepancies"
        )
        return report

    def _calculate_metrics(
        self,
        matches: List[MatchResult],
        discrepancies: List[Discrepancy],
        recoveries: List[RecoveryAttempt],
        disputes: List[DisputeEmail],
    ) -> Dict[str, Any]:
        """
        Calculate summary statistics from reconciliation data.

        Returns:
            Dict of metric name -> value.
        """
        total = len(matches)

        exact_matches = sum(1 for m in matches if m.match_type == MatchType.EXACT)
        fuzzy_matches = sum(1 for m in matches if m.match_type == MatchType.FUZZY)
        partial_matches = sum(1 for m in matches if m.match_type == MatchType.PARTIAL)
        unmatched = sum(1 for m in matches if m.match_type == MatchType.UNMATCHED)

        matched_count = exact_matches + fuzzy_matches + partial_matches
        match_rate = (matched_count / total * 100) if total > 0 else 0

        recoveries_attempted = len(recoveries)
        recoveries_successful = sum(
            1 for r in recoveries if r.status == RecoveryStatus.RECOVERED
        )
        recovery_rate = (
            (recoveries_successful / recoveries_attempted * 100)
            if recoveries_attempted > 0
            else 0
        )

        # Discrepancy breakdown by type
        disc_by_type = {}
        for d in discrepancies:
            dtype = d.type.value
            disc_by_type[dtype] = disc_by_type.get(dtype, 0) + 1

        # Discrepancy breakdown by severity
        disc_by_severity = {}
        for d in discrepancies:
            sev = d.severity.value
            disc_by_severity[sev] = disc_by_severity.get(sev, 0) + 1

        # Total value at risk (from unmatched transactions)
        value_at_risk = sum(
            m.transaction_a.amount
            for m in matches
            if m.match_type == MatchType.UNMATCHED
        )

        # Value recovered
        value_recovered = sum(
            0  # We don't have amount on RecoveryAttempt, so approximate
            for r in recoveries
            if r.status == RecoveryStatus.RECOVERED
        )

        return {
            "total_transactions": total,
            "exact_matches": exact_matches,
            "fuzzy_matches": fuzzy_matches,
            "partial_matches": partial_matches,
            "unmatched": unmatched,
            "matched_count": matched_count,
            "match_rate": round(match_rate, 2),
            "discrepancy_count": len(discrepancies),
            "discrepancies_by_type": disc_by_type,
            "discrepancies_by_severity": disc_by_severity,
            "recoveries_attempted": recoveries_attempted,
            "recoveries_successful": recoveries_successful,
            "recovery_rate": round(recovery_rate, 2),
            "disputes_drafted": len(disputes),
            "value_at_risk": round(value_at_risk, 2),
        }

    def _format_details(
        self,
        matches: List[MatchResult],
        discrepancies: List[Discrepancy],
        recoveries: List[RecoveryAttempt],
        disputes: List[DisputeEmail],
    ) -> Dict[str, Any]:
        """
        Format detailed transaction-level breakdown for the report.

        Returns:
            Dict containing categorized transaction details.
        """
        # Matched transactions detail
        matched_details = []
        for m in matches:
            if m.match_type != MatchType.UNMATCHED:
                detail = {
                    "transaction_a_id": m.transaction_a.id,
                    "transaction_b_id": m.transaction_b.id if m.transaction_b else None,
                    "match_type": m.match_type.value,
                    "confidence": m.confidence_score,
                    "amount_a": m.transaction_a.amount,
                    "amount_b": m.transaction_b.amount if m.transaction_b else None,
                    "payer": m.transaction_a.payer_name,
                    "date": m.transaction_a.timestamp.isoformat(),
                }
                matched_details.append(detail)

        # Unmatched transactions detail
        unmatched_details = []
        for m in matches:
            if m.match_type == MatchType.UNMATCHED:
                detail = {
                    "transaction_id": m.transaction_a.id,
                    "source": m.transaction_a.source,
                    "amount": m.transaction_a.amount,
                    "payer": m.transaction_a.payer_name,
                    "date": m.transaction_a.timestamp.isoformat(),
                    "status": m.transaction_a.status.value,
                    "reason": (m.discrepancy_details or {}).get("reason", "Unknown"),
                }
                unmatched_details.append(detail)

        # Discrepancy details
        discrepancy_details = []
        for d in discrepancies:
            detail = {
                "discrepancy_id": d.id,
                "type": d.type.value,
                "severity": d.severity.value,
                "transaction_ids": d.transaction_ids,
                "root_cause": d.root_cause,
                "suggested_action": d.suggested_action,
            }
            discrepancy_details.append(detail)

        # Recovery details
        recovery_details = []
        for r in recoveries:
            detail = {
                "recovery_id": r.id,
                "original_transaction_id": r.original_transaction_id,
                "channel_used": r.channel_used,
                "status": r.status.value,
                "retry_count": r.retry_count,
                "timestamp": r.timestamp.isoformat(),
            }
            recovery_details.append(detail)

        # Dispute details
        dispute_details = []
        for e in disputes:
            detail = {
                "email_id": e.id,
                "recipient": e.recipient,
                "subject": e.subject,
                "status": e.status.value,
                "evidence_refs": e.evidence_refs,
            }
            dispute_details.append(detail)

        return {
            "generated_at": datetime.utcnow().isoformat(),
            "matched_transactions": matched_details,
            "unmatched_transactions": unmatched_details,
            "discrepancies": discrepancy_details,
            "recovery_attempts": recovery_details,
            "dispute_emails": dispute_details,
        }

    def _generate_summary(
        self, merchant_id: str, period: str, metrics: Dict[str, Any]
    ) -> str:
        """Generate a human-readable summary paragraph for the report."""
        total = metrics["total_transactions"]
        matched = metrics["matched_count"]
        match_rate = metrics["match_rate"]
        disc_count = metrics["discrepancy_count"]
        rec_success = metrics["recoveries_successful"]
        rec_total = metrics["recoveries_attempted"]
        disputes = metrics["disputes_drafted"]
        value_at_risk = metrics["value_at_risk"]

        # Overall health assessment
        if match_rate >= 95:
            health = "EXCELLENT"
            health_note = "The reconciliation shows a very high match rate with minimal discrepancies."
        elif match_rate >= 85:
            health = "GOOD"
            health_note = "Most transactions are reconciled, with a manageable number of discrepancies."
        elif match_rate >= 70:
            health = "FAIR"
            health_note = "A notable portion of transactions require attention. Review recommended."
        else:
            health = "NEEDS ATTENTION"
            health_note = "A significant number of transactions are unreconciled. Immediate review required."

        summary = (
            f"RECONCILIATION SUMMARY — Merchant: {merchant_id} | Period: {period}\n"
            f"{'=' * 70}\n\n"
            f"Overall Health: {health}\n"
            f"{health_note}\n\n"
            f"Transaction Matching:\n"
            f"  - Total transactions analyzed: {total}\n"
            f"  - Successfully matched: {matched} ({match_rate:.1f}%)\n"
            f"  - Exact matches: {metrics['exact_matches']}\n"
            f"  - Fuzzy matches: {metrics['fuzzy_matches']}\n"
            f"  - Partial matches: {metrics['partial_matches']}\n"
            f"  - Unmatched: {metrics['unmatched']}\n\n"
            f"Discrepancies:\n"
            f"  - Total discrepancies identified: {disc_count}\n"
        )

        for dtype, count in metrics.get("discrepancies_by_type", {}).items():
            summary += f"  - {dtype.replace('_', ' ').title()}: {count}\n"

        summary += (
            f"\nRecovery:\n"
            f"  - Recovery attempts: {rec_total}\n"
            f"  - Successful recoveries: {rec_success}\n"
            f"  - Recovery rate: {metrics['recovery_rate']:.1f}%\n\n"
            f"Disputes:\n"
            f"  - Dispute emails drafted: {disputes}\n\n"
            f"Financial Impact:\n"
            f"  - Value at risk (unmatched): ${value_at_risk:,.2f}\n"
        )

        return summary
