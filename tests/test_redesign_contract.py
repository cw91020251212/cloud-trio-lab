from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RedesignContractTests(unittest.TestCase):
    def test_home_exposes_two_learning_routes_and_all_ten_courses(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('data-homepage', html)
        self.assertIn('data-mode="self"', html)
        self.assertIn('data-mode="teach"', html)
        self.assertIn('assets/reader-v2.js', html)
        self.assertIn('data-reader-toolbar', html)
        self.assertIn('href="lessons/01.html"', html)
        self.assertIn('href="lessons/05.html"', html)
        self.assertIn('href="lessons/06.html"', html)
        self.assertIn('data-route="core"', html)
        self.assertIn('data-route="elective"', html)
        for number in range(1, 11):
            self.assertIn(f'href="lessons/{number:02}.html"', html)

    def test_every_lesson_has_a_new_shell_real_media_caption_and_practice_route(self):
        for number in range(1, 11):
            code = f"{number:02}"
            with self.subTest(lesson=code):
                html = (ROOT / "lessons" / f"{code}.html").read_text(encoding="utf-8")
                self.assertIn(f'data-lesson="{code}"', html)
                self.assertIn('data-lesson-shell', html)
                self.assertIn('data-mode="self"', html)
                self.assertIn('data-mode="teach"', html)
                self.assertRegex(html, rf'<video\b[^>]*')
                self.assertIn(f'../media/{code}.mp4', html)
                self.assertIn(f'../media/{code}.vtt', html)
                self.assertIn(f'../practice/{code}.zip', html)
                self.assertIn('data-mark-complete', html)
                self.assertIn('data-video-error', html)
                self.assertIn('id="lesson-caption-cues"', html)
                self.assertIn('id="lesson-action-windows"', html)
                self.assertIn('kind="captions"', html)
                self.assertIn('id="watch-extras"', html)
                self.assertIn('id="large-caption-text"', html)
                self.assertIn('class="large-caption-text"', html)
                self.assertIn('id="caption-reset"', html)
                self.assertIn('data-current-step', html)
                cue_data = re.search(r'id="lesson-caption-cues">(.*?)</script>', html, re.S)
                window_data = re.search(r'id="lesson-action-windows">(.*?)</script>', html, re.S)
                self.assertIsNotNone(cue_data)
                self.assertIsNotNone(window_data)
                self.assertTrue(json.loads(cue_data.group(1)))
                self.assertTrue(json.loads(window_data.group(1)))

    def test_first_lesson_clearly_requires_a_computer(self):
        html = (ROOT / "lessons" / "01.html").read_text(encoding="utf-8")
        self.assertRegex(html, r"電腦.{0,80}(手機|手機版).{0,50}(唔適合|不能|不可)|手機.{0,50}(唔適合|不能|不可).{0,80}電腦")

    def test_new_design_has_readable_base_type_and_mobile_layout_rules(self):
        css = (ROOT / "assets" / "learning.css").read_text(encoding="utf-8")
        self.assertRegex(css, r"body\s*\{[^}]*(?:font-size|font)\s*:\s*(?:16px|1rem)")
        self.assertRegex(css, r"@media\s*\(max-width:\s*(?:600|700)px\)")
        self.assertIn("overflow-x: hidden", css)

    def test_interactive_examples_and_share_path_remain_available(self):
        lesson_one = (ROOT / "lessons" / "01.html").read_text(encoding="utf-8")
        lesson_two = (ROOT / "lessons" / "02.html").read_text(encoding="utf-8")
        share = (ROOT / "share.html").read_text(encoding="utf-8")
        self.assertIn('id="soupForm"', lesson_one)
        self.assertIn('id="people"', lesson_one)
        self.assertIn('id="timerStart"', lesson_two)
        self.assertIn('id="timerReset"', lesson_two)
        self.assertIn('id="shareForm"', share)
        script = (ROOT / "assets" / "learning.js").read_text(encoding="utf-8")
        self.assertIn("wa.me/?text=", script)
        self.assertLess(script.index("const shareForm"), script.index("if (!app) return"))
        self.assertIn("IntersectionObserver", script)

    def test_support_pages_use_the_new_design_and_keep_original_destinations(self):
        for page in ("resources.html", "share.html"):
            with self.subTest(page=page):
                html = (ROOT / page).read_text(encoding="utf-8")
                self.assertIn("assets/learning.css", html)
                self.assertIn("assets/learning.js", html)
                self.assertIn("data-reader-toolbar", html)
                self.assertNotIn("assets/site.css", html)
        resources = (ROOT / "resources.html").read_text(encoding="utf-8")
        share = (ROOT / "share.html").read_text(encoding="utf-8")
        for path in ("lessons/03.html", "lessons/04.html", "lessons/06.html", "lessons/09.html", "resources/research.md", "resources/local-evidence.md"):
            self.assertIn(path, resources)
        for path in ("downloads/cloud-trio-course.zip", "practice/all-lessons.zip", "assets/whatsapp-course.jpg", "assets/cloud-trio-icon.png"):
            self.assertIn(path, share)


if __name__ == "__main__":
    unittest.main()
