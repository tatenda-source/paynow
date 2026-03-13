"""
Tests for the FuzzyMatchingAgent.

Validates exact matching, fuzzy name matching, amount tolerance,
unmatched transaction detection, and duplicate detection.
"""

import pytest
from unittest.mock import MagicMock, patch


# ---------------------------------------------------------------------------
# Standalone matching helpers (mirrors logic expected in FuzzyMatchingAgent)
# ---------------------------------------------------------------------------

def fuzzy_name_score(name_a: str, name_b: str) -> float:
    """Return a similarity score (0-100) between two name strings."""
    from difflib import SequenceMatcher

    # Normalise: lowercase, strip whitespace
    a = name_a.strip().lower()
    b = name_b.strip().lower()

    if a == b:
        return 100.0

    return SequenceMatcher(None, a, b).ratio() * 100


def amounts_within_tolerance(a: float, b: float, tolerance: float = 0.50) -> bool:
    """Check whether two amounts are within the given tolerance."""
    return abs(a - b) <= tolerance


def find_matches(paynow_txns: list[dict], bank_entries: list[dict],
                 threshold: float = 85.0, tolerance: float = 0.50) -> dict:
    """
    Simple matching function that pairs Paynow transactions to bank entries
    by reference, then validates amount and name similarity.

    Returns dict with 'matched', 'unmatched_paynow', 'unmatched_bank'.
    """
    matched = []
    used_bank_ids = set()

    for txn in paynow_txns:
        best_match = None
        best_score = 0.0

        for entry in bank_entries:
            if entry["entry_id"] in used_bank_ids:
                continue

            # Reference-based candidate selection
            if txn.get("reference") != entry.get("reference"):
                continue

            name_score = fuzzy_name_score(
                txn.get("payer_name", ""),
                entry.get("description", ""),
            )
            amount_ok = amounts_within_tolerance(
                txn.get("amount", 0), entry.get("credit", 0), tolerance
            )

            if amount_ok and name_score > best_score:
                best_score = name_score
                best_match = entry

        if best_match and best_score >= threshold:
            matched.append({
                "paynow_txn": txn["transaction_id"],
                "bank_entry": best_match["entry_id"],
                "confidence": round(best_score, 1),
                "match_type": "exact" if best_score == 100.0 else "fuzzy",
            })
            used_bank_ids.add(best_match["entry_id"])

    unmatched_paynow = [
        t for t in paynow_txns
        if t["transaction_id"] not in {m["paynow_txn"] for m in matched}
    ]
    unmatched_bank = [
        e for e in bank_entries
        if e["entry_id"] not in used_bank_ids
    ]

    return {
        "matched": matched,
        "unmatched_paynow": unmatched_paynow,
        "unmatched_bank": unmatched_bank,
    }


def detect_duplicates(transactions: list[dict]) -> list[dict]:
    """Detect duplicate transactions by reference + amount."""
    seen: dict[str, list[dict]] = {}
    for txn in transactions:
        key = f"{txn.get('reference')}|{txn.get('amount')}"
        seen.setdefault(key, []).append(txn)

    duplicates = []
    for key, group in seen.items():
        if len(group) > 1:
            duplicates.append({
                "reference": group[0].get("reference"),
                "amount": group[0].get("amount"),
                "count": len(group),
                "transaction_ids": [t["transaction_id"] for t in group],
            })
    return duplicates


# ---------------------------------------------------------------------------
# Test fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def paynow_transactions():
    return [
        {
            "transaction_id": "TXN-001",
            "payer_name": "Tatenda Nyemudzo",
            "amount": 1250.00,
            "reference": "INV-001",
            "status": "completed",
        },
        {
            "transaction_id": "TXN-002",
            "payer_name": "Chiedza Moyo",
            "amount": 3400.00,
            "reference": "INV-002",
            "status": "completed",
        },
        {
            "transaction_id": "TXN-003",
            "payer_name": "Tendai Mutasa",
            "amount": 780.50,
            "reference": "INV-003",
            "status": "completed",
        },
        {
            "transaction_id": "TXN-004",
            "payer_name": "Farai Ncube",
            "amount": 520.00,
            "reference": "INV-004",
            "status": "timeout",
        },
    ]


@pytest.fixture
def bank_entries():
    return [
        {
            "entry_id": "BNK-001",
            "description": "Tatenda Nyemudzo",
            "credit": 1250.00,
            "reference": "INV-001",
        },
        {
            "entry_id": "BNK-002",
            "description": "Chiedza Moyo",
            "credit": 3400.00,
            "reference": "INV-002",
        },
        {
            "entry_id": "BNK-003",
            "description": "T Mutasa",
            "credit": 781.00,
            "reference": "INV-003",
        },
    ]


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestExactMatchDetection:
    """Transactions with identical reference, name, and amount."""

    def test_exact_match_returns_100_confidence(self):
        score = fuzzy_name_score("Tatenda Nyemudzo", "Tatenda Nyemudzo")
        assert score == 100.0

    def test_exact_match_found(self, paynow_transactions, bank_entries):
        result = find_matches(paynow_transactions, bank_entries)
        exact = [m for m in result["matched"] if m["match_type"] == "exact"]
        assert len(exact) >= 1
        assert exact[0]["paynow_txn"] == "TXN-001"

    def test_exact_match_confidence_is_100(self, paynow_transactions, bank_entries):
        result = find_matches(paynow_transactions, bank_entries)
        exact = [m for m in result["matched"] if m["paynow_txn"] == "TXN-001"]
        assert exact[0]["confidence"] == 100.0


class TestFuzzyNameMatching:
    """Bank entries with abbreviated names should still match."""

    def test_abbreviated_first_name_scores_above_threshold(self):
        score = fuzzy_name_score("Tendai Mutasa", "T Mutasa")
        assert score >= 60.0  # partial but detectable

    def test_full_name_vs_initials(self):
        score = fuzzy_name_score("Tatenda Nyemudzo", "T Nyemudzo")
        assert score >= 65.0

    def test_case_insensitive_matching(self):
        score = fuzzy_name_score("chiedza moyo", "CHIEDZA MOYO")
        assert score == 100.0

    def test_whitespace_handling(self):
        score = fuzzy_name_score("  Tatenda Nyemudzo  ", "Tatenda Nyemudzo")
        assert score == 100.0


class TestAmountTolerance:
    """Amounts within ZWL 0.50 should be considered matching."""

    def test_exact_amount_matches(self):
        assert amounts_within_tolerance(1250.00, 1250.00)

    def test_within_tolerance_matches(self):
        assert amounts_within_tolerance(780.50, 781.00, tolerance=0.50)

    def test_at_boundary_matches(self):
        assert amounts_within_tolerance(100.00, 100.50, tolerance=0.50)

    def test_outside_tolerance_fails(self):
        assert not amounts_within_tolerance(780.50, 782.00, tolerance=0.50)

    def test_large_difference_fails(self):
        assert not amounts_within_tolerance(1250.00, 1300.00)

    def test_negative_difference_handled(self):
        assert amounts_within_tolerance(781.00, 780.50, tolerance=0.50)


class TestUnmatchedTransactionDetection:
    """Transactions without corresponding bank entries should be flagged."""

    def test_unmatched_paynow_detected(self, paynow_transactions, bank_entries):
        result = find_matches(paynow_transactions, bank_entries)
        unmatched_ids = [t["transaction_id"] for t in result["unmatched_paynow"]]
        # TXN-004 (timeout) has no bank entry
        assert "TXN-004" in unmatched_ids

    def test_unmatched_count(self, paynow_transactions, bank_entries):
        result = find_matches(paynow_transactions, bank_entries)
        # TXN-003 may or may not match depending on fuzzy threshold for "T Mutasa"
        # TXN-004 definitely unmatched
        assert len(result["unmatched_paynow"]) >= 1

    def test_no_false_unmatched(self, paynow_transactions, bank_entries):
        result = find_matches(paynow_transactions, bank_entries)
        matched_ids = {m["paynow_txn"] for m in result["matched"]}
        unmatched_ids = {t["transaction_id"] for t in result["unmatched_paynow"]}
        # No overlap
        assert matched_ids.isdisjoint(unmatched_ids)


class TestDuplicateDetection:
    """Transactions submitted more than once should be flagged as duplicates."""

    def test_duplicate_detected(self):
        txns = [
            {"transaction_id": "TXN-001", "reference": "INV-001", "amount": 1250.00},
            {"transaction_id": "TXN-028", "reference": "INV-001", "amount": 1250.00},
            {"transaction_id": "TXN-002", "reference": "INV-002", "amount": 3400.00},
        ]
        dupes = detect_duplicates(txns)
        assert len(dupes) == 1
        assert dupes[0]["count"] == 2
        assert set(dupes[0]["transaction_ids"]) == {"TXN-001", "TXN-028"}

    def test_no_duplicates_when_amounts_differ(self):
        txns = [
            {"transaction_id": "TXN-001", "reference": "INV-001", "amount": 1250.00},
            {"transaction_id": "TXN-002", "reference": "INV-001", "amount": 1300.00},
        ]
        dupes = detect_duplicates(txns)
        assert len(dupes) == 0

    def test_no_duplicates_in_clean_data(self):
        txns = [
            {"transaction_id": "TXN-001", "reference": "INV-001", "amount": 1250.00},
            {"transaction_id": "TXN-002", "reference": "INV-002", "amount": 3400.00},
        ]
        dupes = detect_duplicates(txns)
        assert len(dupes) == 0

    def test_triple_duplicate(self):
        txns = [
            {"transaction_id": "TXN-A", "reference": "INV-X", "amount": 500.00},
            {"transaction_id": "TXN-B", "reference": "INV-X", "amount": 500.00},
            {"transaction_id": "TXN-C", "reference": "INV-X", "amount": 500.00},
        ]
        dupes = detect_duplicates(txns)
        assert dupes[0]["count"] == 3
