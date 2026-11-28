import datetime as dt
import json
import pathlib
import re
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]


class LearningCatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.discoveries = json.loads((ROOT / "data" / "discoveries.json").read_text(encoding="utf-8"))["discoveries"]
        cls.subjects = json.loads((ROOT / "data" / "learning-paths.json").read_text(encoding="utf-8"))["subjects"]

    def test_discovery_catalogue_has_unique_consecutive_reviewed_dates(self):
        self.assertEqual(100, len(self.discoveries))
        dates = [dt.date.fromisoformat(item["date"]) for item in self.discoveries]
        self.assertEqual(100, len(set(dates)))
        self.assertEqual(sorted(dates), dates)
        self.assertEqual(dt.date(2026, 10, 24), dates[0])
        self.assertEqual(dt.date(2027, 1, 31), dates[-1])
        self.assertEqual(100, len({item["id"] for item in self.discoveries}))
        self.assertEqual(100, len({item["title"] for item in self.discoveries}))

    def test_discoveries_have_authoritative_sources_and_consistent_quizzes(self):
        for item in self.discoveries:
            self.assertTrue(item["source"].startswith("https://") and "nasa.gov" in item["source"])
            self.assertGreaterEqual(len(item["answers"]), 2)
            self.assertIn(item["correct"], range(len(item["answers"])))
            self.assertTrue(item["imageLink"].startswith("https://images.nasa.gov/"))

    def test_discovery_images_and_fallbacks_are_unique_nasa_assets(self):
        """Asset IDs, rather than rendition URLs, prevent visually repeated discoveries."""
        asset_ids = []
        image_url_pattern = re.compile(r"^https://images-assets\.nasa\.gov/image/([^/]+)/\1~thumb\.jpg$")
        detail_url_pattern = re.compile(r"^https://images\.nasa\.gov/details/([^/]+)/$")
        for item in self.discoveries:
            self.assertTrue(item["imageAssetId"])
            self.assertTrue(item["credit"])
            self.assertEqual(item["imageAssetId"], image_url_pattern.fullmatch(item["image"]).group(1))
            self.assertEqual(item["imageAssetId"], detail_url_pattern.fullmatch(item["imageLink"]).group(1))
            asset_ids.append(item["imageAssetId"])
            self.assertEqual(1, len(item["fallbackImages"]), item["id"])
            for fallback in item["fallbackImages"]:
                self.assertTrue(fallback["credit"])
                self.assertEqual(fallback["imageAssetId"], image_url_pattern.fullmatch(fallback["image"]).group(1))
                self.assertEqual(fallback["imageAssetId"], detail_url_pattern.fullmatch(fallback["imageLink"]).group(1))
                asset_ids.append(fallback["imageAssetId"])
        self.assertEqual(200, len(asset_ids))
        self.assertEqual(len(asset_ids), len(set(asset_ids)), "primary, fallback, or rendition source is repeated")

    def test_course_has_three_subjects_fifteen_chapters_and_actual_lessons(self):
        self.assertEqual(3, len(self.subjects))
        chapters = [chapter for subject in self.subjects for chapter in subject["chapters"]]
        lessons = [lesson for chapter in chapters for lesson in chapter["lessons"]]
        self.assertEqual(15, len(chapters))
        self.assertEqual(15, len(lessons))
        for chapter in chapters:
            self.assertTrue(chapter["intro"])
            self.assertTrue(chapter["lessons"])
        for lesson in lessons:
            self.assertTrue(lesson["source"].startswith("https://") and "nasa.gov" in lesson["source"])
            self.assertIn(lesson["correct"], range(len(lesson["answers"])))

    def test_utc_date_rule_handles_leap_day_as_a_normal_sparse_lookup(self):
        by_date = {item["date"]: item for item in self.discoveries}
        self.assertIsNone(by_date.get("2028-02-29"))
        self.assertEqual("earth-rotation", by_date["2026-10-24"]["id"])


if __name__ == "__main__":
    unittest.main()
