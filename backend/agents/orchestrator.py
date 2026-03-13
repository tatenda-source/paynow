"""
OracleOrchestrator — Orchestrates the full reconciliation pipeline by
coordinating all agents in sequence: ingestion -> matching -> analysis ->
recovery -> dispute drafting -> reporting.
"""

import logging
from typing import List, Optional

from backend.agents.ingestion_agent import DataIngestionAgent
from backend.agents.matching_agent import FuzzyMatchingAgent
from backend.agents.analysis_agent import RootCauseAnalysisAgent
from backend.agents.recovery_agent import RecoveryAgent
from backend.agents.dispute_agent import DisputeDraftingAgent
from backend.agents.reporting_agent import ReportingAgent
from backend.models.schemas import (
    MatchType,
    ReconciliationReport,
    Transaction,
    TransactionStatus,
)

logger = logging.getLogger(__name__)


class OracleOrchestrator:
    """
    Master orchestrator that coordinates the entire reconciliation workflow.
    Each step feeds into the next, building up the full reconciliation picture.
    """

    def __init__(self, merchant_name: str = "Reconciliation Oracle Client"):
        """
        Initialize the orchestrator and all sub-agents.

        Args:
            merchant_name: Name of the merchant for dispute email headers.
        """
        self.ingestion_agent = DataIngestionAgent()
        self.matching_agent = FuzzyMatchingAgent()
        self.analysis_agent = RootCauseAnalysisAgent()
        self.recovery_agent = RecoveryAgent()
        self.dispute_agent = DisputeDraftingAgent(merchant_name=merchant_name)
        self.reporting_agent = ReportingAgent()

        logger.info("OracleOrchestrator initialized with all sub-agents")

    def run_reconciliation(
        self,
        merchant_id: str,
        period: str,
        paynow_api_url: str = "https://api.paynow.co.zw/v1/transactions",
        paynow_api_key: str = "demo-key",
        bank_file: Optional[str] = None,
        merchant_file: Optional[str] = None,
    ) -> ReconciliationReport:
        """
        Execute the full reconciliation pipeline.

        Args:
            merchant_id: The merchant to reconcile.
            period: Reconciliation period string (e.g., '2026-03-01 to 2026-03-07').
            paynow_api_url: Paynow API endpoint.
            paynow_api_key: Paynow API authentication key.
            bank_file: Path to the bank statement file (CSV or PDF). Optional.
            merchant_file: Path to the merchant records file (CSV). Optional.

        Returns:
            A comprehensive ReconciliationReport.
        """
        logger.info(
            f"{'=' * 60}\n"
            f"  RECONCILIATION PIPELINE START\n"
            f"  Merchant: {merchant_id} | Period: {period}\n"
            f"{'=' * 60}"
        )

        # ── STEP 1: Data Ingestion ──────────────────────────────────
        logger.info("[STEP 1/6] Data Ingestion — Collecting transaction data from all sources")

        paynow_transactions = self.ingestion_agent.ingest_paynow(paynow_api_url, paynow_api_key)
        logger.info(f"  -> Paynow: {len(paynow_transactions)} transactions ingested")

        bank_transactions: List[Transaction] = []
        if bank_file:
            bank_transactions = self.ingestion_agent.parse_bank_statement(bank_file)
            logger.info(f"  -> Bank: {len(bank_transactions)} transactions parsed")
        else:
            logger.info("  -> Bank: No bank file provided, skipping")

        merchant_transactions: List[Transaction] = []
        if merchant_file:
            merchant_transactions = self.ingestion_agent.parse_merchant_records(merchant_file)
            logger.info(f"  -> Merchant: {len(merchant_transactions)} transactions parsed")
        else:
            logger.info("  -> Merchant: No merchant file provided, skipping")

        # Determine which two sources to match
        # Priority: Paynow vs Bank, fallback to Paynow vs Merchant
        if bank_transactions:
            source_a = paynow_transactions
            source_b = bank_transactions
            logger.info("  -> Matching: Paynow vs Bank")
        elif merchant_transactions:
            source_a = paynow_transactions
            source_b = merchant_transactions
            logger.info("  -> Matching: Paynow vs Merchant")
        else:
            # No secondary source — run with just Paynow data
            source_a = paynow_transactions
            source_b = []
            logger.warning("  -> No secondary source available for matching")

        # ── STEP 2: Transaction Matching ────────────────────────────
        logger.info("[STEP 2/6] Transaction Matching — Cross-referencing sources")

        matches = self.matching_agent.match_transactions(source_a, source_b)

        exact = sum(1 for m in matches if m.match_type == MatchType.EXACT)
        fuzzy = sum(1 for m in matches if m.match_type == MatchType.FUZZY)
        partial = sum(1 for m in matches if m.match_type == MatchType.PARTIAL)
        unmatched_count = sum(1 for m in matches if m.match_type == MatchType.UNMATCHED)

        logger.info(
            f"  -> Results: {exact} exact, {fuzzy} fuzzy, {partial} partial, "
            f"{unmatched_count} unmatched"
        )

        # ── STEP 3: Root Cause Analysis ─────────────────────────────
        logger.info("[STEP 3/6] Root Cause Analysis — Investigating discrepancies")

        unmatched_results = [m for m in matches if m.match_type == MatchType.UNMATCHED]
        partial_results = [m for m in matches if m.match_type == MatchType.PARTIAL]

        discrepancies = self.analysis_agent.analyze_discrepancies(
            unmatched=unmatched_results,
            partial_matches=partial_results,
        )
        logger.info(f"  -> {len(discrepancies)} discrepancies analyzed with root causes")

        # ── STEP 4: Recovery Attempts ───────────────────────────────
        logger.info("[STEP 4/6] Recovery — Attempting to recover failed transactions")

        failed_transactions = [
            m.transaction_a for m in matches
            if m.transaction_a.status == TransactionStatus.FAILED
        ]

        recoveries = []
        if failed_transactions:
            recoveries = self.recovery_agent.attempt_recovery(failed_transactions)
            successful = sum(1 for r in recoveries if r.status.value == "recovered")
            logger.info(
                f"  -> {len(recoveries)} recovery attempts, {successful} successful"
            )
        else:
            logger.info("  -> No failed transactions to recover")

        # ── STEP 5: Dispute Drafting ────────────────────────────────
        logger.info("[STEP 5/6] Dispute Drafting — Generating dispute emails")

        disputes = []
        if discrepancies:
            disputes = self.dispute_agent.draft_disputes(discrepancies)
            logger.info(f"  -> {len(disputes)} dispute emails drafted")
        else:
            logger.info("  -> No discrepancies to dispute")

        # ── STEP 6: Report Generation ──────────────────────────────
        logger.info("[STEP 6/6] Reporting — Compiling final reconciliation report")

        report = self.reporting_agent.generate_report(
            merchant_id=merchant_id,
            period=period,
            matches=matches,
            discrepancies=discrepancies,
            recoveries=recoveries,
            disputes=disputes,
        )

        logger.info(
            f"{'=' * 60}\n"
            f"  RECONCILIATION PIPELINE COMPLETE\n"
            f"  Total transactions: {report.total_transactions}\n"
            f"  Matched: {report.matched_count}\n"
            f"  Discrepancies: {report.discrepancy_count}\n"
            f"  Recoveries: {report.recovery_count}\n"
            f"{'=' * 60}"
        )

        return report
