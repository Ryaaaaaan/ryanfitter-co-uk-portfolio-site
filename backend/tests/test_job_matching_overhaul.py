"""Regression coverage for the evidence-based matching and discovery model."""
import json
import tempfile
import unittest
from unittest.mock import patch

from backend.job_matches import MatchStore, normalize, scan, FeedResult
from backend.job_profile import eligibility, parse_hours, profile


def listing(**changes):
    return normalize({
        "title": "Shopify Specialist", "company": "Synthetic Retail",
        "description": "Fully remote. Manage a Shopify store and improve product catalogue workflows.",
        "hours": "18 hours/week", "employment_type": "Part-time", "location": "UK",
        "source": "Reed", "source_id": "100", "apply_url": "https://example.com/jobs/100",
        **changes,
    })


class EvidenceTests(unittest.TestCase):
    def test_warning_does_not_change_scores(self):
        args = ("Shopify Specialist", "Fully remote. Shopify catalogue.", "Part-time", "18 hours/week", "UK")
        plain = profile(*args)
        for source in ("Reed", "Adzuna", "Himalayas"):
            warned = profile(*args, warning="Hybrid, office attendance required, SFCC essential", source=source)
            for key in ("score", "cv_score", "lifestyle_score", "evidence_score", "remote_group"):
                self.assertEqual(plain[key], warned[key])

    def test_hours_parsing(self):
        for text, expected in [
            ("37.5 hours/week", (37.5, 37.5)), ("15–20 hours per week", (15,20)),
            ("working fifteen to twenty hours each week", (15,20)),
            ("contracted hours: 18.5", (18.5,18.5)),
            ("Customer support available 40 hours per week.", (None,None)),
            ("Business hours: 35 hours/week. Part-time 18 hours/week.", (18,18)),
            ("Operating hours 8-12 hours per day", (None,None)),
        ]:
            with self.subTest(text=text):
                self.assertEqual(parse_hours(text), expected)

    def test_remote_classifications(self):
        for text, group in [
            ("Fully remote; no office attendance required.", "remote"),
            ("Remote-first, optional office attendance", "optional"),
            ("Fully remote; optional 2 days in office", "optional"),
            ("Fully remote; occasional mandatory office attendance", "occasional"),
            ("Hybrid, 2 days in office", "hybrid"),
            ("Office-based", "office"),
            ("Fully remote; hybrid arrangement", "contradictory"),
            ("Onsite merchandising, onsite optimisation and onsite search", "unknown"),
            ("Remote-first", "remote_first"),
        ]:
            with self.subTest(text=text):
                result = profile("Shopify Specialist", text, "Part-time", "18 hours", "UK")
                self.assertEqual(result["remote_group"], group)

    def test_specialism_and_context(self):
        self.assertGreaterEqual(listing()["score"], 90)
        for title in ("Merchant Success Manager", "Implementation Specialist", "Technical Support Specialist", "Digital Project Manager"):
            self.assertTrue(eligibility(title, "Shopify merchant platform integrations, catalogue and inventory")[0])
            if title != "Merchant Success Manager":
                self.assertFalse(eligibility(title, "Manage general relationships and schedules")[0])
        self.assertFalse(eligibility("Backend Software Engineer", "Shopify")[0])
        self.assertFalse(eligibility("Chief Marketing Officer", "Shopify")[0])
        for unrelated in ("Governance, Risk & Compliance Officer", "Warehouse Support Specialist", "Business Development Specialist"):
            self.assertFalse(eligibility(unrelated, "Manage product catalogue and Shopify inventory")[0])

    def test_unknown_is_less_confident_than_confirmed(self):
        unknown = profile("Shopify Specialist", "Shopify catalogue", "", "", "")
        excellent = listing()
        self.assertGreater(excellent["evidence_score"], unknown["evidence_score"])
        self.assertGreater(unknown["score"], 60)
        self.assertFalse(unknown["mismatches"])


class PersistenceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = MatchStore(folder.name + "/jobs.sqlite3")

    def insert(self, *rows):
        return self.store.finish(self.store.begin(), list(rows), [], 1)

    def test_identity_and_manual_state(self):
        first = listing()
        self.insert(first)
        self.store.state(first["key"], "saved")
        repeat = listing(apply_url="https://example.com/jobs/100?utm_source=test")
        different = listing(source_id="101",apply_url="https://example.com/jobs/101",location="London")
        self.assertEqual(self.insert(repeat,different)["added"], 1)
        self.assertEqual(self.store.get(first["key"])["state"], "saved")
        self.assertEqual(self.store.get(different["key"])["location"], "London")

    def test_rich_description_survives_excerpt(self):
        full = listing(description="Shopify catalogue. " + "Responsibilities for product data. " * 200 + "Fully remote.")
        self.insert(full)
        self.insert(listing(description="Shopify store",description_quality="excerpt"))
        retained = self.store.get(full["key"])
        self.assertEqual(retained["description"], full["description"])
        self.assertEqual(retained["score"], full["score"])

    def test_all_retained_rows_are_visible(self):
        rows = [listing(source_id=str(i),apply_url=f"https://example.com/jobs/{i}") for i in range(1000,1320)]
        self.insert(*rows)
        self.assertEqual(self.store.list()["total_retained"], 323)
        self.assertEqual(len(self.store.list()["matches"]), 323)

    def test_partial_feed_retains_successful_rows_and_diagnostics(self):
        result = FeedResult(5)
        result.raw = 3
        result.evaluated = 2
        result.rejected["Insufficient role evidence"] = 1
        result.extend([listing(),listing()])
        result.issues.append("HTTPError (HTTP 429)")
        with patch("backend.job_matches.source_registry",return_value=[("Reed",lambda:result,True)]):
            summary = scan(self.store)
        self.assertEqual(summary["status"], "partial")
        self.assertEqual(summary["added"], 1)
        self.assertEqual(summary["sources"][0]["duplicates"], 1)
        self.assertEqual(summary["sources"][0]["raw"], 3)
