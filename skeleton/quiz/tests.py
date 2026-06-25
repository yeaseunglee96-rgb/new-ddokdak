import json
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management import call_command
from django.test import TestCase

from quiz.models import QuizOption, QuizQuestion


class QuizDataCommandTests(TestCase):
    def test_load_command_is_idempotent(self):
        data = [
            {
                "id": 1,
                "category": "일반",
                "type": "경제이론",
                "level": 1,
                "question": "테스트 문제",
                "options": [
                    {"content": "오답 1", "is_correct": False},
                    {"content": "정답", "is_correct": True},
                    {"content": "오답 2", "is_correct": False},
                    {"content": "오답 3", "is_correct": False},
                ],
                "answer": 2,
                "source": {},
                "explanation": "테스트 해설",
                "vulnerability_analysis": {
                    "weakness": "테스트 개념",
                    "feedback": "테스트 피드백",
                },
            }
        ]

        with TemporaryDirectory() as directory:
            path = Path(directory) / "quiz.json"
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8-sig")
            call_command("load_quiz_data", file=str(path), stdout=StringIO())
            call_command("load_quiz_data", file=str(path), stdout=StringIO())

        self.assertEqual(QuizQuestion.objects.count(), 1)
        self.assertEqual(QuizOption.objects.count(), 4)
        self.assertEqual(QuizQuestion.objects.get().answer_index, 2)
