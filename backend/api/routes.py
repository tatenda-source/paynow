"""
Reconciliation Oracle — API Routes
Flask blueprint providing all REST endpoints and page-serving routes.
"""

import uuid
from datetime import datetime, timedelta

from flask import Blueprint, jsonify, render_template, request

api_bp = Blueprint("api", __name__)

# ---------------------------------------------------------------------------
# In-memory job store (replaced by a proper queue / DB in production)
# ---------------------------------------------------------------------------
_jobs: dict[str, dict] = {}

# ---------------------------------------------------------------------------
# Mock data helpers
# ---------------------------------------------------------------------------

MOCK_TRANSACTIONS = [
    {
        "id": "TXN-20260301-001",
        "merchant_id": "M4521",
        "payer_name": "Tatenda Nyemudzo",
        "payer_phone": "0771234567",
        "amount": 1250.00,
        "currency": "ZWL",
        "status": "completed",
        "payment_method": "ecocash",
        "reference": "INV-2026-0101",
        "source": "paynow",
        "timestamp": "2026-03-01T09:15:00Z",
    },
    {
        "id": "TXN-20260301-002",
        "merchant_id": "M4521",
        "payer_name": "Chiedza Moyo",
        "payer_phone": "0712345678",
        "amount": 3400.00,
        "currency": "ZWL",
        "status": "completed",
        "payment_method": "innbucks",
        "reference": "INV-2026-0102",
        "source": "paynow",
        "timestamp": "2026-03-01T10:30:00Z",
    },
    {
        "id": "TXN-20260302-003",
        "merchant_id": "M4522",
        "payer_name": "Tendai Mutasa",
        "payer_phone": "0773456789",
        "amount": 780.50,
        "currency": "ZWL",
        "status": "completed",
        "payment_method": "card",
        "reference": "INV-2026-0103",
        "source": "paynow",
        "timestamp": "2026-03-02T08:45:00Z",
    },
    {
        "id": "TXN-20260302-004",
        "merchant_id": "M4521",
        "payer_name": "Rumbidzai Chipunza",
        "payer_phone": "0714567890",
        "amount": 150.00,
        "currency": "ZWL",
        "status": "failed",
        "payment_method": "ecocash",
        "reference": "INV-2026-0104",
        "source": "paynow",
        "timestamp": "2026-03-02T14:20:00Z",
    },
    {
        "id": "TXN-20260303-005",
        "merchant_id": "M4522",
        "payer_name": "Tapiwa Mhandu",
        "payer_phone": "0775678901",
        "amount": 4200.00,
        "currency": "ZWL",
        "status": "completed",
        "payment_method": "bank_transfer",
        "reference": "INV-2026-0105",
        "source": "paynow",
        "timestamp": "2026-03-03T11:00:00Z",
    },
    {
        "id": "TXN-20260303-006",
        "merchant_id": "M4521",
        "payer_name": "Farai Ncube",
        "payer_phone": "0716789012",
        "amount": 520.00,
        "currency": "ZWL",
        "status": "timeout",
        "payment_method": "ecocash",
        "reference": "INV-2026-0106",
        "source": "paynow",
        "timestamp": "2026-03-03T15:45:00Z",
    },
    {
        "id": "TXN-20260304-007",
        "merchant_id": "M4522",
        "payer_name": "Nyasha Dube",
        "payer_phone": "0777890123",
        "amount": 99.00,
        "currency": "ZWL",
        "status": "completed",
        "payment_method": "innbucks",
        "reference": "INV-2026-0107",
        "source": "paynow",
        "timestamp": "2026-03-04T09:00:00Z",
    },
    {
        "id": "TXN-20260305-008",
        "merchant_id": "M4521",
        "payer_name": "Kudzai Makoni",
        "payer_phone": "0718901234",
        "amount": 2750.00,
        "currency": "ZWL",
        "status": "completed",
        "payment_method": "card",
        "reference": "INV-2026-0108",
        "source": "paynow",
        "timestamp": "2026-03-05T13:30:00Z",
    },
    {
        "id": "TXN-20260306-009",
        "merchant_id": "M4521",
        "payer_name": "Blessing Chirwa",
        "payer_phone": "0779012345",
        "amount": 600.00,
        "currency": "ZWL",
        "status": "pending",
        "payment_method": "ecocash",
        "reference": "INV-2026-0109",
        "source": "paynow",
        "timestamp": "2026-03-06T16:00:00Z",
    },
    {
        "id": "TXN-20260307-010",
        "merchant_id": "M4522",
        "payer_name": "Rudo Mapfumo",
        "payer_phone": "0710123456",
        "amount": 1800.00,
        "currency": "ZWL",
        "status": "completed",
        "payment_method": "bank_transfer",
        "reference": "INV-2026-0110",
        "source": "paynow",
        "timestamp": "2026-03-07T10:15:00Z",
    },
]

MOCK_MATCHES = [
    {
        "id": "MATCH-001",
        "paynow_txn": "TXN-20260301-001",
        "bank_entry": "BNK-001",
        "merchant_record": "SALE-001",
        "confidence": 97.5,
        "match_type": "exact",
        "amount_paynow": 1250.00,
        "amount_bank": 1250.00,
        "payer": "Tatenda Nyemudzo",
    },
    {
        "id": "MATCH-002",
        "paynow_txn": "TXN-20260301-002",
        "bank_entry": "BNK-002",
        "merchant_record": "SALE-002",
        "confidence": 92.0,
        "match_type": "fuzzy",
        "amount_paynow": 3400.00,
        "amount_bank": 3400.00,
        "payer": "Chiedza Moyo",
    },
    {
        "id": "MATCH-003",
        "paynow_txn": "TXN-20260302-003",
        "bank_entry": "BNK-003",
        "merchant_record": "SALE-004",
        "confidence": 88.3,
        "match_type": "fuzzy",
        "amount_paynow": 780.50,
        "amount_bank": 781.00,
        "payer": "Tendai Mutasa",
    },
    {
        "id": "MATCH-004",
        "paynow_txn": "TXN-20260303-005",
        "bank_entry": "BNK-005",
        "merchant_record": "SALE-006",
        "confidence": 95.1,
        "match_type": "exact",
        "amount_paynow": 4200.00,
        "amount_bank": 4200.00,
        "payer": "Tapiwa Mhandu",
    },
    {
        "id": "MATCH-005",
        "paynow_txn": "TXN-20260305-008",
        "bank_entry": "BNK-008",
        "merchant_record": None,
        "confidence": 85.0,
        "match_type": "partial",
        "amount_paynow": 2750.00,
        "amount_bank": 2750.00,
        "payer": "Kudzai Makoni",
    },
]

MOCK_DISCREPANCIES = [
    {
        "id": "DISC-001",
        "transaction_ids": ["TXN-20260302-003"],
        "type": "amount_mismatch",
        "severity": "low",
        "paynow_amount": 780.50,
        "bank_amount": 781.00,
        "difference": 0.50,
        "root_cause": "Bank rounded the settlement amount to the nearest dollar during batch processing.",
        "suggested_action": "Accept the bank amount; discrepancy falls within ZWL 0.50 tolerance.",
    },
    {
        "id": "DISC-002",
        "transaction_ids": ["TXN-20260302-004"],
        "type": "missing",
        "severity": "high",
        "paynow_amount": 150.00,
        "bank_amount": None,
        "difference": 150.00,
        "root_cause": "Transaction failed on Paynow but the customer was debited via EcoCash. Reversal not initiated.",
        "suggested_action": "Initiate EcoCash reversal via Paynow merchant portal. Notify customer Rumbidzai Chipunza.",
    },
    {
        "id": "DISC-003",
        "transaction_ids": ["TXN-20260303-006"],
        "type": "missing",
        "severity": "medium",
        "paynow_amount": 520.00,
        "bank_amount": None,
        "difference": 520.00,
        "root_cause": "EcoCash timeout — funds left in escrow. Paynow did not receive confirmation callback.",
        "suggested_action": "Query EcoCash transaction status via USSD *151# or contact Econet merchant support.",
    },
    {
        "id": "DISC-004",
        "transaction_ids": ["TXN-20260305-008"],
        "type": "missing",
        "severity": "medium",
        "paynow_amount": 2750.00,
        "bank_amount": 2750.00,
        "difference": 0.00,
        "root_cause": "No matching merchant sales record found. Possible unrecorded over-the-counter sale.",
        "suggested_action": "Verify with merchant M4521 whether sale was captured in their POS system.",
    },
    {
        "id": "DISC-005",
        "transaction_ids": ["TXN-20260301-001", "TXN-20260301-001-DUP"],
        "type": "duplicate",
        "severity": "high",
        "paynow_amount": 1250.00,
        "bank_amount": 2500.00,
        "difference": 1250.00,
        "root_cause": "Duplicate Paynow submission due to network retry. Customer charged twice.",
        "suggested_action": "Reverse duplicate charge TXN-20260301-001-DUP and credit ZWL 1,250 to Tatenda Nyemudzo.",
    },
]

MOCK_DISPUTES = [
    {
        "id": "DISP-001",
        "discrepancy_id": "DISC-002",
        "recipient": "disputes@paynow.co.zw",
        "subject": "Failed Transaction Reversal Required — TXN-20260302-004",
        "body": (
            "Dear Paynow Disputes Team,\n\n"
            "Transaction TXN-20260302-004 for ZWL 150.00 from Rumbidzai Chipunza "
            "(EcoCash 0714567890) failed on 2 March 2026 but the customer's mobile "
            "money account was debited.\n\n"
            "Please initiate an immediate reversal.\n\n"
            "Merchant: M4521\nReference: INV-2026-0104\n\n"
            "Regards,\nReconciliation Oracle"
        ),
        "evidence_refs": ["TXN-20260302-004", "DISC-002"],
        "status": "draft",
        "created_at": "2026-03-08T10:00:00Z",
    },
    {
        "id": "DISP-002",
        "discrepancy_id": "DISC-005",
        "recipient": "disputes@paynow.co.zw",
        "subject": "Duplicate Charge Reversal — TXN-20260301-001-DUP",
        "body": (
            "Dear Paynow Disputes Team,\n\n"
            "Customer Tatenda Nyemudzo was charged twice for the same transaction "
            "(INV-2026-0101) on 1 March 2026.\n\n"
            "Original: TXN-20260301-001 — ZWL 1,250.00\n"
            "Duplicate: TXN-20260301-001-DUP — ZWL 1,250.00\n\n"
            "Please reverse the duplicate and confirm.\n\n"
            "Merchant: M4521\n\n"
            "Regards,\nReconciliation Oracle"
        ),
        "evidence_refs": ["TXN-20260301-001", "TXN-20260301-001-DUP", "DISC-005"],
        "status": "draft",
        "created_at": "2026-03-08T10:05:00Z",
    },
    {
        "id": "DISP-003",
        "discrepancy_id": "DISC-003",
        "recipient": "merchant.support@econet.co.zw",
        "subject": "EcoCash Timeout Inquiry — TXN-20260303-006",
        "body": (
            "Dear Econet Merchant Support,\n\n"
            "An EcoCash payment of ZWL 520.00 by Farai Ncube (0716789012) on "
            "3 March 2026 timed out. The funds appear to be held in escrow.\n\n"
            "Please confirm the transaction status and release or reverse funds.\n\n"
            "Paynow Reference: INV-2026-0106\nMerchant: M4521\n\n"
            "Regards,\nReconciliation Oracle"
        ),
        "evidence_refs": ["TXN-20260303-006", "DISC-003"],
        "status": "draft",
        "created_at": "2026-03-08T10:10:00Z",
    },
]

# ---------------------------------------------------------------------------
# Page-serving routes
# ---------------------------------------------------------------------------


@api_bp.route("/")
def dashboard_page():
    """Serve the main dashboard page."""
    return render_template("dashboard.html")


@api_bp.route("/transactions")
def transactions_page():
    """Serve the transactions page."""
    return render_template("transactions.html")


@api_bp.route("/reconciliation")
def reconciliation_page():
    """Serve the reconciliation page."""
    return render_template("reconciliation.html")


@api_bp.route("/disputes")
def disputes_page():
    """Serve the disputes page."""
    return render_template("disputes.html")


@api_bp.route("/reports")
def reports_page():
    """Serve the reports page."""
    return render_template("reports.html")


# ---------------------------------------------------------------------------
# API endpoints
# ---------------------------------------------------------------------------


@api_bp.route("/api/dashboard", methods=["GET"])
def get_dashboard():
    """Return high-level KPI data for the dashboard."""
    data = {
        "total_transactions": 30,
        "match_rate": 83.3,
        "discrepancies": 5,
        "recovery_rate": 40.0,
        "pending_disputes": 3,
        "recent_activity": [
            {
                "timestamp": "2026-03-08T10:10:00Z",
                "event": "Dispute draft created for EcoCash timeout (DISP-003)",
            },
            {
                "timestamp": "2026-03-08T10:05:00Z",
                "event": "Duplicate charge detected — TXN-20260301-001-DUP",
            },
            {
                "timestamp": "2026-03-08T10:00:00Z",
                "event": "Reconciliation run completed for M4521 & M4522",
            },
            {
                "timestamp": "2026-03-07T18:00:00Z",
                "event": "Bank statement imported — 25 entries",
            },
            {
                "timestamp": "2026-03-07T17:45:00Z",
                "event": "Paynow transactions synced — 30 records",
            },
        ],
        "currency": "ZWL",
        "period": "2026-03-01 to 2026-03-10",
    }
    return jsonify(data)


@api_bp.route("/api/transactions", methods=["GET"])
def get_transactions():
    """Return paginated, filterable transaction list."""
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    source_filter = request.args.get("source")
    status_filter = request.args.get("status")
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")

    results = list(MOCK_TRANSACTIONS)

    # Apply filters
    if source_filter:
        results = [t for t in results if t["source"] == source_filter]
    if status_filter:
        results = [t for t in results if t["status"] == status_filter]
    if date_from:
        results = [t for t in results if t["timestamp"] >= date_from]
    if date_to:
        results = [t for t in results if t["timestamp"] <= date_to]

    total = len(results)
    start = (page - 1) * per_page
    end = start + per_page
    paginated = results[start:end]

    return jsonify(
        {
            "transactions": paginated,
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "pages": (total + per_page - 1) // per_page,
            },
        }
    )


@api_bp.route("/api/reconcile", methods=["POST"])
def trigger_reconciliation():
    """Trigger a new reconciliation run."""
    try:
        job_id = str(uuid.uuid4())[:8]
        _jobs[job_id] = {
            "job_id": job_id,
            "status": "running",
            "started_at": datetime.utcnow().isoformat() + "Z",
            "current_agent": "DataIngestionAgent",
            "progress": 10,
            "agents_completed": [],
            "agents_remaining": [
                "DataIngestionAgent",
                "FuzzyMatchingAgent",
                "DiscrepancyDetectionAgent",
                "RecoveryAgent",
                "DisputeDraftingAgent",
                "ReportingAgent",
            ],
        }
        return jsonify({"job_id": job_id, "status": "started"}), 202
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@api_bp.route("/api/reconcile/status/<job_id>", methods=["GET"])
def reconciliation_status(job_id: str):
    """Return progress of a reconciliation job."""
    job = _jobs.get(job_id)
    if not job:
        return jsonify({"error": f"Job {job_id} not found"}), 404
    return jsonify(job)


@api_bp.route("/api/matches", methods=["GET"])
def get_matches():
    """Return match results from the most recent reconciliation."""
    return jsonify(
        {
            "matches": MOCK_MATCHES,
            "summary": {
                "total": len(MOCK_MATCHES),
                "exact": sum(1 for m in MOCK_MATCHES if m["match_type"] == "exact"),
                "fuzzy": sum(1 for m in MOCK_MATCHES if m["match_type"] == "fuzzy"),
                "partial": sum(1 for m in MOCK_MATCHES if m["match_type"] == "partial"),
            },
        }
    )


@api_bp.route("/api/discrepancies", methods=["GET"])
def get_discrepancies():
    """Return discrepancies with root-cause analysis."""
    return jsonify(
        {
            "discrepancies": MOCK_DISCREPANCIES,
            "summary": {
                "total": len(MOCK_DISCREPANCIES),
                "by_type": {
                    "missing": sum(
                        1 for d in MOCK_DISCREPANCIES if d["type"] == "missing"
                    ),
                    "amount_mismatch": sum(
                        1 for d in MOCK_DISCREPANCIES if d["type"] == "amount_mismatch"
                    ),
                    "duplicate": sum(
                        1 for d in MOCK_DISCREPANCIES if d["type"] == "duplicate"
                    ),
                },
                "by_severity": {
                    "low": sum(
                        1 for d in MOCK_DISCREPANCIES if d["severity"] == "low"
                    ),
                    "medium": sum(
                        1 for d in MOCK_DISCREPANCIES if d["severity"] == "medium"
                    ),
                    "high": sum(
                        1 for d in MOCK_DISCREPANCIES if d["severity"] == "high"
                    ),
                },
                "total_difference_zwl": sum(
                    d["difference"] for d in MOCK_DISCREPANCIES
                ),
            },
        }
    )


@api_bp.route("/api/disputes", methods=["GET"])
def get_disputes():
    """Return dispute email drafts."""
    return jsonify(
        {
            "disputes": MOCK_DISPUTES,
            "summary": {
                "total": len(MOCK_DISPUTES),
                "draft": sum(1 for d in MOCK_DISPUTES if d["status"] == "draft"),
                "sent": sum(1 for d in MOCK_DISPUTES if d["status"] == "sent"),
            },
        }
    )


@api_bp.route("/api/disputes/<dispute_id>/send", methods=["POST"])
def send_dispute(dispute_id: str):
    """Mark a dispute as sent."""
    dispute = next((d for d in MOCK_DISPUTES if d["id"] == dispute_id), None)
    if not dispute:
        return jsonify({"error": f"Dispute {dispute_id} not found"}), 404

    dispute["status"] = "sent"
    dispute["sent_at"] = datetime.utcnow().isoformat() + "Z"
    return jsonify({"message": f"Dispute {dispute_id} marked as sent", "dispute": dispute})


@api_bp.route("/api/reports/<merchant_id>", methods=["GET"])
def get_report(merchant_id: str):
    """Return a reconciliation report for the given merchant."""
    if merchant_id not in ("M4521", "M4522"):
        return jsonify({"error": f"Merchant {merchant_id} not found"}), 404

    report = {
        "merchant_id": merchant_id,
        "period": "2026-03-01 to 2026-03-10",
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "total_transactions": 18 if merchant_id == "M4521" else 12,
        "matched_count": 14 if merchant_id == "M4521" else 11,
        "discrepancy_count": 4 if merchant_id == "M4521" else 1,
        "recovery_count": 1,
        "match_rate": 77.8 if merchant_id == "M4521" else 91.7,
        "total_volume_zwl": 15_470.00 if merchant_id == "M4521" else 9_279.50,
        "summary": (
            f"Reconciliation for merchant {merchant_id} covering 1–10 March 2026. "
            f"{'4 discrepancies identified including 1 duplicate charge and 1 failed reversal.' if merchant_id == 'M4521' else '1 minor amount rounding discrepancy detected.'}"
        ),
        "details": {
            "sources_compared": [
                "Paynow transactions",
                "Bank settlement statement",
                "Merchant sales records",
            ],
            "matching_method": "Multi-source fuzzy matching (threshold: 85%)",
            "amount_tolerance": "ZWL 0.50",
        },
    }
    return jsonify(report)


@api_bp.route("/api/reports/<merchant_id>/download", methods=["GET"])
def download_report(merchant_id: str):
    """Generate a downloadable reconciliation report (returns JSON representation)."""
    if merchant_id not in ("M4521", "M4522"):
        return jsonify({"error": f"Merchant {merchant_id} not found"}), 404

    report_content = {
        "title": f"Reconciliation Report — {merchant_id}",
        "period": "2026-03-01 to 2026-03-10",
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "sections": {
            "overview": {
                "total_transactions": 18 if merchant_id == "M4521" else 12,
                "matched": 14 if merchant_id == "M4521" else 11,
                "unmatched": 4 if merchant_id == "M4521" else 1,
                "match_rate_pct": 77.8 if merchant_id == "M4521" else 91.7,
            },
            "discrepancies": [
                d
                for d in MOCK_DISCREPANCIES
                if (merchant_id == "M4521")
                or d["id"] == "DISC-001"  # M4522 only has the rounding one
            ],
            "disputes_raised": [
                {"id": d["id"], "subject": d["subject"], "status": d["status"]}
                for d in MOCK_DISPUTES
            ],
            "recommendations": [
                "Automate EcoCash timeout retries via Paynow webhook callbacks.",
                "Enable duplicate-detection middleware on the payment gateway.",
                "Reconcile daily instead of weekly to catch discrepancies earlier.",
            ],
        },
    }

    response = jsonify(report_content)
    response.headers["Content-Disposition"] = (
        f"attachment; filename=reconciliation_{merchant_id}_{datetime.utcnow().strftime('%Y%m%d')}.json"
    )
    return response
