#!/usr/bin/env python3
"""Focused regression checks for the UD-CCAR-F DOCX import."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class UdCcArFImportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = json.loads((ROOT / "site" / "ud-ccar-f.json").read_text())
        cls.report = json.loads((ROOT / "site" / "ud-ccar-f-import-report.json").read_text())

    def test_complete_practice_test_and_scenario_counts(self):
        self.assertEqual(len(self.dataset["questions"]), 360)
        self.assertEqual([test["questionCount"] for test in self.dataset["practiceTests"]], [60] * 6)
        self.assertEqual(len(self.dataset["scenarios"]), 6)

    def test_word_answer_keys_support_single_and_multiple_select(self):
        self.assertEqual(self.report["singleSelectQuestions"], 283)
        self.assertEqual(self.report["multiSelectQuestions"], 77)
        self.assertTrue(any(len(q["correctAnswers"]) > 1 for q in self.dataset["questions"]))
        self.assertTrue(all(q["correctAnswers"] for q in self.dataset["questions"]))

    def test_unusual_choice_counts_remain_in_scored_quiz(self):
        review_ids = set(self.report["questionsRequiringManualReview"])
        self.assertEqual(
            review_ids,
            {
                "UD-CCAR-F-PT06-Q030",
                "UD-CCAR-F-PT06-Q059",
                "UD-CCAR-F-PT06-Q060",
            },
        )
        questions_by_id = {q["id"]: q for q in self.dataset["questions"]}
        self.assertTrue(all(questions_by_id[qid]["scorable"] for qid in review_ids))
        self.assertEqual(sum(q["scorable"] for q in self.dataset["questions"]), 360)
        self.assertEqual(len(questions_by_id["UD-CCAR-F-PT06-Q060"]["correctAnswers"]), 2)

    def test_ids_and_answer_order_are_unique_and_stable(self):
        questions = self.dataset["questions"]
        self.assertEqual(len({q["id"] for q in questions}), len(questions))
        self.assertEqual(sum(len(q["options"]) for q in questions), self.report["totalAnswerChoices"])
        self.assertEqual(questions[0]["options"][0]["id"], "A")
        self.assertEqual(questions[0]["options"][1]["id"], "B")
        self.assertGreater(self.report["nativeAlphabeticalNumberedOptions"], 0)
        self.assertEqual(
            [(q["practiceTest"], q["questionNumber"]) for q in questions],
            [(test, number) for test in range(1, 7) for number in range(1, 61)],
        )

    def test_quiz_preserves_ud_source_order_and_submits_multiple_selections(self):
        app = (ROOT / "site" / "app.js").read_text()
        self.assertIn(
            'const pool = state.bank === "ud-ccar-f" ? questions : [...questions].sort(() => Math.random() - 0.5);',
            app,
        )
        self.assertIn('data-choice="submit"', app)

    def test_navigation_opens_the_selected_quiz_bank_directly(self):
        destination = 'href="ud-ccar-f-quiz.html"'
        for page in ("index.html", "study.html", "quiz.html", "ud-ccar-f-quiz.html"):
            html = (ROOT / "site" / page).read_text()
            self.assertIn(destination, html, page)
            self.assertIn("UD-CCAR-F 360-Question Quiz", html, page)
        quiz_hub = (ROOT / "site" / "quiz.html").read_text()
        self.assertNotIn('data-bank="ud-ccar-f"', quiz_hub)
        self.assertIn('data-page="ud-ccar-f-quiz"', (ROOT / "site" / "ud-ccar-f-quiz.html").read_text())


class UdCcArFSnippetTests(unittest.TestCase):
    """site/ud-ccar-f-snippets.json (built by scripts/build_snippets.py) must cover every question."""

    @classmethod
    def setUpClass(cls):
        cls.dataset = json.loads((ROOT / "site" / "ud-ccar-f.json").read_text())
        cls.snippets = json.loads((ROOT / "site" / "ud-ccar-f-snippets.json").read_text())

    def test_every_question_has_a_snippet_template(self):
        ids = {q["id"] for q in self.dataset["questions"]}
        ud_keys = {k for k in self.snippets["map"] if not k.startswith(("ccaf:", "ccao:"))}
        self.assertEqual(ud_keys, ids)
        self.assertTrue(set(self.snippets["map"].values()) <= set(self.snippets["templates"]))

    def test_quiz_hub_banks_are_fully_mapped(self):
        for bank, expected in (("ccaf", 227), ("ccao", 91)):
            ids = set()
            for path in (ROOT / bank / "jsonl").glob("domain*.jsonl"):
                for line in path.read_text().splitlines():
                    if line.strip():
                        ids.add(int(json.loads(line)["id"]))
            self.assertEqual(len(ids), expected)
            mapped = {int(k.split(":")[1]) for k in self.snippets["map"] if k.startswith(f"{bank}:")}
            self.assertEqual(mapped, ids, bank)

    def test_app_js_looks_up_hub_snippets_by_bank_prefixed_id(self):
        app = (ROOT / "site" / "app.js").read_text()
        self.assertIn("`${state.bank}:${question.id}`", app)

    def test_templates_have_context_answer_and_tip(self):
        for key, template in self.snippets["templates"].items():
            for part in ("ctx", "ans"):
                self.assertTrue(template[part], f"{key}.{part} is empty")
                for block in template[part]:
                    self.assertTrue(block["label"] and block["lang"] and block["code"].strip(), key)
            self.assertTrue(template["tip"], f"{key} has no tip")


if __name__ == "__main__":
    unittest.main()
