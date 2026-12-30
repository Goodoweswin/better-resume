"""Run with python3 -B -m unittest discover -s tests. Full checks require the export tools."""

import base64
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from PIL import Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build


class ExportTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.src = self.home / "in.html"
        self.body = (ROOT / "examples/operations.html").read_text(encoding="utf-8")
        self.out = self.home / "proof"

    def export(self, html, *args):
        self.src.write_text(html, encoding="utf-8")
        with patch.object(sys, "argv", ["build.py", str(self.src), str(self.out), *args]):
            options = build.parse_options()
            build.build(options)
        self.assertEqual(html, self.src.read_text(encoding="utf-8"))
        return json.loads((self.out / "files/validation.json").read_text(encoding="utf-8"))

    def test_default_one_page_and_private_metadata(self):
        html = self.body.replace(
            "</title>",
            "OldDraft</title><!--OldDraft-->"
            '<script type="application/ld+json">{"name":"OldDraft"}</script>',
        )
        html = html.replace("mailto:alex@example.org", "https://example.org").replace(
            "alex@example.org", "Portfolio"
        )
        report = self.export(html)
        self.assertEqual((report["paper"], report["max_pages"]), ("A4", 1))
        self.assertEqual((report["pdf_pages"], report["word_render_pages"]), (1, 1))
        files = self.out / "files"
        self.assertNotIn("OldDraft", (files / "resume.html").read_text(encoding="utf-8"))
        self.assertNotIn("OldDraft", str(PdfReader(next(files.glob("*.pdf"))).metadata))
        with ZipFile(next(files.glob("*.docx"))) as doc:
            self.assertNotIn(b"OldDraft", doc.read("docProps/core.xml"))

    def test_language_and_paper_are_independent(self):
        report = self.export(self.body, "--lang", "zh", "--paper", "letter", "--spacing", "1.2")
        self.assertEqual((report["paper"], report["document_language"]), ("Letter", "en"))
        self.assertEqual((report["pdf_pages"], report["word_render_pages"]), (1, 1))
        self.assertIn("size: Letter", (self.out / "files/resume.html").read_text(encoding="utf-8"))

    def test_optional_portrait_matches_supplied_file(self):
        portrait = self.home / "placeholder.png"
        Image.new("RGB", (90, 120), "#164b45").save(portrait)
        data = base64.b64encode(portrait.read_bytes()).decode("ascii")
        html = self.body.replace(
            "</header>",
            f'<img class="portrait" alt="Sample" src="data:image/png;base64,{data}"></header>',
        )
        report = self.export(html, "--portrait", str(portrait))
        self.assertTrue(report["portrait_present"])
        self.assertTrue(report["portrait_compared_to_file"])

    def test_hidden_name_is_not_used_for_filenames(self):
        with self.assertRaisesRegex(ValueError, "nonempty h1"):
            self.export(self.body.replace("<h1>", "<h1 hidden>"))
        self.assertFalse(self.out.exists())

    def test_unfilled_template(self):
        with self.assertRaises(ValueError):
            self.export((ROOT / "assets/resume.html").read_text(encoding="utf-8"))
        self.assertFalse(self.out.exists())

    def test_old_email_in_link(self):
        with self.assertRaises(ValueError):
            self.export(
                self.body.replace("mailto:alex", "mailto:previous"), "--exclude", "previous@"
            )
        self.assertFalse(self.out.exists())

    def test_default_blocks_second_page(self):
        html = self.body.replace(
            "</style>", "@media print {section + section {break-before:page}}</style>"
        )
        with self.assertRaisesRegex(ValueError, "PDF rendered"):
            self.export(html)
        self.assertFalse((self.out / "files/validation.json").exists())

    def test_mobile_preview_follows_content_height(self):
        # A short page should end at the last row. Also cover a full scroll.
        for height in (430, 1270):
            with self.subTest(height=height):
                review = self.home / str(height)
                review.mkdir()
                self.src.write_text(
                    '<!doctype html><style>body{margin:0}main{height:%dpx}</style>'
                    '<main><header><h1 style="margin:0">Sample</h1></header></main>' % height,
                    encoding="utf-8",
                )
                build.print_html(self.src, review, "A4")
                with Image.open(review / "mobile.png") as preview:
                    self.assertEqual(preview.size, (390, height))

    def test_word_overflow(self):
        with self.assertRaisesRegex(ValueError, "WORD rendered"):
            self.export(self.body, "--spacing", "3")
        self.assertFalse((self.out / "files/validation.json").exists())

    def test_missing_office_preserves_pdf_without_passing(self):
        with patch.object(build, "render_word", side_effect=FileNotFoundError("soffice")):
            with self.assertRaisesRegex(ValueError, "pagination is unverified"):
                self.export(self.body)
        self.assertEqual(len(list((self.out / "files").glob("*.pdf"))), 1)
        self.assertFalse((self.out / "files/validation.json").exists())


if __name__ == "__main__":
    unittest.main()
