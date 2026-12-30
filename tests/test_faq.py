import os
import tempfile
import unittest
from unittest.mock import patch

import faq
import service
from app import app


class TestFaqRetrieval(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sections = faq.load_sections()
        cls.client = app.test_client()

    def setUp(self):
        ask_patcher = patch("service.ask_model", return_value=None)
        ask_patcher.start()
        self.addCleanup(ask_patcher.stop)

    # Five tutor-guide retrieval tests against real data/faq.md
    def test_library_question(self):
        result = service.answer_question("When is the library open?")
        self.assertTrue(result["ok"])
        self.assertEqual(result["mode"], "faq_fallback")
        self.assertEqual(result["source"], "Library Timing")
        self.assertEqual(
            result["answer"],
            "The Library is open Monday to Saturday from 9:30 am to 5:00 pm. "
            "It is closed on Sundays and public holidays.",
        )

    def test_attendance_question(self):
        result = service.answer_question("What is the minimum attendance rule?")
        self.assertTrue(result["ok"])
        self.assertEqual(result["mode"], "faq_fallback")
        self.assertEqual(result["source"], "Attendance rule")
        self.assertEqual(
            result["answer"],
            "Students need at least 75 percent attendance in each subject "
            "to write the semester exam.",
        )

    def test_bonafide_certificate_question(self):
        result = service.answer_question("How do I get a bonafide certificate?")
        self.assertTrue(result["ok"])
        self.assertEqual(result["mode"], "faq_fallback")
        self.assertEqual(result["source"], "Bonafide certificate")
        self.assertEqual(
            result["answer"],
            "Request a bonafide certificate at the college office. "
            "It is ready in two working days.",
        )

    def test_case_insensitive_and_plural_matching(self):
        result = service.answer_question("What are the HOSTEL RULES?")
        self.assertTrue(result["ok"])
        self.assertEqual(result["mode"], "faq_fallback")
        self.assertEqual(result["source"], "Hostel rules")
        self.assertIn("8:30 pm", result["answer"])

    def test_unrelated_cricket_question_returns_none(self):
        match = faq.search("Who won yesterday's cricket match?", self.sections)
        self.assertIsNone(match)

        result = service.answer_question("Who won yesterday's cricket match?")
        self.assertEqual(
            result,
            {
                "ok": True,
                "answer": "I do not know. Please contact the college office.",
                "mode": "unknown",
                "source": None,
            },
        )

    # Additional student-defined retrieval test
    def test_bus_pass_preserves_short_and_double_s_words(self):
        result = service.answer_question("How do I apply for a bus pass?")
        self.assertTrue(result["ok"])
        self.assertEqual(result["mode"], "faq_fallback")
        self.assertEqual(result["source"], "Bus pass")
        self.assertIn("transport office", result["answer"])

    # Controlled sample FAQ tests for scoring, threshold, and equal-score ties
    def test_heading_match_scores_higher_than_body_match(self):
        sample = [
            {"title": "General Notice", "text": "Visit the library desk for forms."},
            {"title": "Library Desk", "text": "Open on weekdays."},
        ]
        match = faq.search("library", sample)
        self.assertIsNotNone(match)
        self.assertEqual(match["title"], "Library Desk")

    def test_minimum_threshold_rejects_weak_single_body_match(self):
        sample = [
            {"title": "General Notice", "text": "Bring your umbrella during rain."},
        ]
        match = faq.search("umbrella", sample)
        self.assertIsNone(match)

    def test_equal_scores_keep_first_matching_section(self):
        sample = [
            {"title": "First Topic", "text": "Submit form alpha."},
            {"title": "Second Topic", "text": "Submit form alpha."},
        ]
        match = faq.search("alpha beta", sample)
        # "alpha" matches body only (1 pt each) -> below minimum=2 -> None
        self.assertIsNone(match)

        # Two body matches tie at 2 points each -> keeps first section
        match_tie = faq.search("submit alpha", sample)
        self.assertIsNotNone(match_tie)
        self.assertEqual(match_tie["title"], "First Topic")

    # Day 17 regression checks and validation isolation
    def test_invalid_inputs_do_not_trigger_faq_retrieval(self):
        invalid_cases = [
            ("", "Please type a question."),
            ("   \t\n ", "Please type a question."),
            ("a" * 301, "Please keep it under 300 letters."),
            (" " + ("a" * 300), "Please keep it under 300 letters."),
        ]
        with patch("service.load_sections") as mock_load, patch("service.search") as mock_search:
            for question, expected_msg in invalid_cases:
                with self.subTest(question=repr(question[:20])):
                    result = service.answer_question(question)
                    self.assertEqual(
                        result,
                        {
                            "ok": False,
                            "answer": expected_msg,
                            "mode": "error",
                            "source": None,
                        },
                    )
            mock_load.assert_not_called()
            mock_search.assert_not_called()

    def test_300_character_question_is_accepted(self):
        result = service.answer_question("a" * 300)
        self.assertTrue(result["ok"])
        self.assertEqual(result["mode"], "unknown")
        self.assertEqual(result["answer"], "I do not know. Please contact the college office.")
        self.assertIsNone(result["source"])

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_load_sections_from_different_working_directory(self):
        original_cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp_dir:
            try:
                os.chdir(tmp_dir)
                sections = faq.load_sections()
            finally:
                os.chdir(original_cwd)

        self.assertEqual(len(sections), 10)
        titles = [section["title"] for section in sections]
        self.assertIn("Library Timing", titles)
        self.assertIn("Attendance rule", titles)

    def test_web_post_renders_faq_answer_and_escapes_html(self):
        ok_resp = self.client.post("/", data={"question": "When is the library open?"})
        ok_html = ok_resp.get_data(as_text=True)
        self.assertEqual(ok_resp.status_code, 200)
        self.assertIn("Library Timing", ok_html)
        self.assertIn("9:30 am to 5:00 pm", ok_html)
        self.assertIn('class="reply faq_fallback"', ok_html)
        self.assertNotIn("Written by AI from the FAQ. Check important details.", ok_html)

        xss = "<script>alert(1)</script>"
        xss_resp = self.client.post("/", data={"question": xss})
        xss_html = xss_resp.get_data(as_text=True)
        self.assertEqual(xss_resp.status_code, 200)
        self.assertNotIn(xss, xss_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", xss_html)


if __name__ == "__main__":
    unittest.main()
