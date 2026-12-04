import contextlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlparse

import update_quiz
import import_admin_questions


class QuizBuildTests(unittest.TestCase):
    def test_build_preserves_subject_and_keeps_other_courses_separate(self):
        question = {
            "question": "Which option is correct?",
            "type": "single",
            "options": [
                {"text": "Correct", "correct": True},
                {"text": "Incorrect", "correct": False},
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            courses = root / "courses"
            courses.mkdir()
            (root / "manifest.json").write_text(json.dumps({"image-hash": question}))
            curated = {
                **question,
                "subject": "admin_identity",
                "source": "https://docs.github.com/example",
            }
            (courses / "admin.json").write_text(json.dumps([curated, curated]))
            (root / "template.html").write_text("__QUESTIONS_DATA__")
            paths = {
                "MANIFEST": str(root / "manifest.json"),
                "COURSES_DIR": str(courses),
                "TEMPLATE": str(root / "template.html"),
                "QUESTIONS_JSON": str(root / "questions.json"),
                "QUIZ_HTML": str(root / "quiz.html"),
                "DESKTOP_COPY": str(root / "desktop.html"),
            }
            with patch.multiple(update_quiz, **paths), contextlib.redirect_stdout(io.StringIO()):
                built = update_quiz.build()

            self.assertEqual(len(built), 2)
            self.assertEqual(built[0]["course"], "foundations")
            self.assertNotIn("subject", built[0])
            self.assertEqual(built[1]["course"], "admin")
            self.assertEqual(built[1]["subject"], "admin_identity")
            self.assertEqual(built[1]["source"], curated["source"])
            self.assertEqual(json.loads((root / "questions.json").read_text()), built)
            self.assertEqual(json.loads((root / "quiz.html").read_text()), built)

    def test_admin_questions_have_usable_answers_and_known_subjects(self):
        root = Path(__file__).parent
        questions = json.loads((root / "courses" / "admin.json").read_text())
        template = (root / "template.html").read_text()
        self.assertEqual(len(questions), 97)
        for subject in {
            "admin_identity",
            "admin_enterprise",
            "admin_security",
            "admin_actions",
            "admin_usage",
        }:
            self.assertRegex(template, rf"key:'{re.escape(subject)}'")

        seen = set()
        for index, question in enumerate(questions, 1):
            with self.subTest(question=question["question"]):
                key = update_quiz.norm(question["question"])
                self.assertTrue(key)
                self.assertNotIn(key, seen)
                seen.add(key)
                options = question["options"]
                self.assertGreaterEqual(len(options), 2)
                self.assertEqual(len({update_quiz.norm(o["text"]) for o in options}), len(options))
                self.assertTrue(all(o["text"].strip() and isinstance(o["correct"], bool) for o in options))
                correct = sum(o["correct"] for o in options)
                self.assertLess(correct, len(options))
                if question["type"] == "single":
                    self.assertEqual(correct, 1)
                else:
                    self.assertEqual(question["type"], "multiple")
                    self.assertGreater(correct, 1)
                if question["explanation"]:
                    self.assertTrue(question["explanation"].strip())
                source = urlparse(question["source"])
                self.assertEqual(source.scheme, "https")
                source_path = root / "courses" / "admin-source" / "questions" / f"question-{index:03}.md"
                original = import_admin_questions.parse_question(source_path)
                self.assertEqual(question["question"], original["question"])
                self.assertEqual(question["options"], original["options"])
                self.assertEqual(question["source"], original["source"])

    def test_build_includes_every_admin_question(self):
        root = Path(__file__).parent
        expected = []
        for path in (root / "courses").glob("admin*.json"):
            expected.extend(json.loads(path.read_text()))
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            paths = {
                "QUESTIONS_JSON": str(output / "questions.json"),
                "QUIZ_HTML": str(output / "quiz.html"),
                "DESKTOP_COPY": str(output / "desktop.html"),
            }
            with patch.multiple(update_quiz, **paths), contextlib.redirect_stdout(io.StringIO()):
                built = update_quiz.build()
        actual = [q for q in built if q["course"] == "admin"]
        self.assertEqual(len(actual), 127)
        self.assertEqual(
            {(q["question"], q.get("subject"), q["source"]) for q in actual},
            {(q["question"], q.get("subject"), q["source"]) for q in expected},
        )

    def test_certforge_additions_are_valid_distinct_and_attributed(self):
        root = Path(__file__).parent
        questions = json.loads((root / "courses" / "admin-certforge.json").read_text())
        self.assertEqual(len(questions), 12)
        self.assertTrue((root / "courses" / "admin-certforge-source" / "LICENSE").is_file())
        self.assertIn(
            "c21d5c3c3b86e35c41c523e12076b738339504b5",
            (root / "courses" / "admin-certforge-source" / "README.md").read_text(),
        )

        all_questions = []
        for path in (root / "courses").glob("admin*.json"):
            all_questions.extend(json.loads(path.read_text()))
        prompts = [update_quiz.norm(q["question"]) for q in all_questions]
        self.assertEqual(len(prompts), len(set(prompts)))

        for question in questions:
            with self.subTest(question=question["question"]):
                options = question["options"]
                self.assertEqual(sum(option["correct"] for option in options), 1)
                self.assertEqual(len({update_quiz.norm(o["text"]) for o in options}), len(options))
                self.assertEqual(question["course"], "admin")
                self.assertIn(
                    question["subject"],
                    {"admin_identity", "admin_enterprise", "admin_security", "admin_actions", "admin_usage"},
                )
                self.assertTrue(question["source"].startswith("https://"))

    def test_lgmorand_additions_are_valid_distinct_and_attributed(self):
        root = Path(__file__).parent
        questions = json.loads((root / "courses" / "admin-lgmorand.json").read_text())
        self.assertEqual(len(questions), 18)
        self.assertTrue((root / "courses" / "admin-lgmorand-source" / "LICENSE").is_file())
        self.assertTrue(
            (root / "courses" / "admin-lgmorand-source" / "exam-github-administration.md").is_file()
        )
        self.assertIn(
            "ea54822679af92b3009c1379c5eac48354c45cc1",
            (root / "courses" / "admin-lgmorand-source" / "README.md").read_text(),
        )

        all_questions = []
        for path in (root / "courses").glob("admin*.json"):
            all_questions.extend(json.loads(path.read_text()))
        prompts = [update_quiz.norm(q["question"]) for q in all_questions]
        self.assertEqual(len(prompts), len(set(prompts)))

        for question in questions:
            with self.subTest(question=question["question"]):
                options = question["options"]
                self.assertEqual(sum(option["correct"] for option in options), 1)
                self.assertEqual(len({update_quiz.norm(o["text"]) for o in options}), len(options))
                self.assertEqual(question["course"], "admin")
                self.assertIn(
                    question["subject"],
                    {"admin_identity", "admin_enterprise", "admin_security", "admin_actions", "admin_usage"},
                )
                self.assertTrue(question["source"].startswith("https://docs.github.com/"))


if __name__ == "__main__":
    unittest.main()
