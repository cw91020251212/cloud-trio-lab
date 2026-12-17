from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = ROOT / "preview"
APPROVED_PROXY_PATHS = {
    "/media/03.mp4",
    "/media/05.mp4",
    "/media/07.mp4",
    "/media/08.mp4",
    "/media/09.mp4",
    "/media/10.mp4",
    "/downloads/cloud-trio-course.zip",
}
RUNTIME_ROOT_FILES = (
    "index.html", "resources.html", "share.html", "manifest.webmanifest",
    "icon.png", "icon-192.png", "share-card.jpg",
)
RUNTIME_DIRECTORIES = (
    "assets", "classic", "course", "downloads", "lessons", "media", "practice", "resources",
)


class PreviewBuildTests(unittest.TestCase):
    def test_worker_proxies_only_the_approved_large_paths_to_a_fixed_origin(self):
        worker = (PREVIEW / "worker.mjs").read_text(encoding="utf-8")
        match = re.search(r"const LARGE_PUBLIC_FILES = new Set\(\[(.*?)\]\);", worker, re.S)
        self.assertIsNotNone(match)
        paths = set(re.findall(r"'([^']+)'", match.group(1)))
        self.assertEqual(paths, APPROVED_PROXY_PATHS)
        self.assertIn("const SOURCE_ROOT = 'https://cw91020251212.github.io/cloud-trio-lab';", worker)
        self.assertIn("redirect: 'manual'", worker)

    def test_html_paths_and_range_routes_are_explicit(self):
        config = json.loads((PREVIEW / "wrangler.jsonc").read_text(encoding="utf-8"))
        self.assertEqual(config["assets"]["html_handling"], "none")
        routes = set(config["assets"]["run_worker_first"])
        self.assertTrue(APPROVED_PROXY_PATHS.issubset(routes))
        self.assertEqual(routes, {f"/media/{number:02d}.mp4" for number in range(1, 11)} | {"/downloads/cloud-trio-course.zip"})
        worker = (PREVIEW / "worker.mjs").read_text(encoding="utf-8")
        self.assertIn("content-range", worker.lower())
        self.assertIn("index.html", worker)
        self.assertIn("incoming.pathname === '/'", worker)

    def test_staging_omits_only_proxy_files_and_respects_temporary_asset_limits(self):
        with tempfile.TemporaryDirectory(prefix="cloud-trio-stage-") as temp:
            destination = Path(temp) / "stage"
            result = subprocess.run(
                [sys.executable, str(PREVIEW / "build_preview.py"), str(destination)],
                check=False, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
            public = destination / "public"
            self.assertTrue(public.is_dir())
            for path in APPROVED_PROXY_PATHS:
                self.assertFalse((public / path.lstrip("/")).exists(), path)
            files = [path for path in public.rglob("*") if path.is_file()]
            self.assertLessEqual(len(files), 1000)
            self.assertTrue(all(path.stat().st_size <= 5 * 1024 * 1024 for path in files))
            expected = []
            for filename in RUNTIME_ROOT_FILES:
                source = ROOT / filename
                if source.is_file() and f"/{filename}" not in APPROVED_PROXY_PATHS:
                    expected.append(filename)
            for directory in RUNTIME_DIRECTORIES:
                source_dir = ROOT / directory
                if source_dir.exists():
                    expected.extend(
                        source.relative_to(ROOT).as_posix()
                        for source in source_dir.rglob("*")
                        if source.is_file() and source.relative_to(ROOT).as_posix() not in {p.lstrip("/") for p in APPROVED_PROXY_PATHS}
                    )
            for relative in expected:
                self.assertTrue((public / relative).is_file(), relative)


if __name__ == "__main__":
    unittest.main()
