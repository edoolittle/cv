"""Synthetic PDF regressions, independent of the current CV content."""
import unittest

import pymupdf as pdf

from check_layout import check_page


class LayoutTest(unittest.TestCase):
    def setUp(self):
        self.doc = pdf.open()
        self.addCleanup(self.doc.close)
        self.page = self.doc.new_page(width=612, height=792)
        self.page.draw_line((54, 734), (558, 734))
        self.page.insert_text((54, 746), "CV 1 of 1", fontsize=8)

    def line(self, y, value, x=54):
        self.page.insert_text((x, y), value, fontsize=10)

    def heading(self, y, value="Research"):
        self.page.insert_text((54, y), value, fontsize=14.4)
        self.page.draw_line((54, y + 4), (558, y + 4))

    def expect(self, severity, phrase):
        findings = list(check_page(self.page, 1))
        self.assertTrue(any(level == severity and phrase in msg
                            for level, msg in findings), findings)

    def test_good_layout(self):
        self.heading(75)
        self.line(100, "A citation. DOI")
        self.line(650, "Last entry")
        self.assertEqual(list(check_page(self.page, 1)), [])

    def test_link_and_whitespace(self):
        self.line(75, "Article")
        self.line(90, "DOI")
        self.expect("error", "Isolated link")
        self.expect("warning", "unused")

    def test_heading_at_bottom(self):
        self.heading(700)
        self.expect("error", "without content")

    def test_crowded_heading(self):
        self.line(76, "Entry")
        self.heading(94)
        self.line(110, "Body")
        self.expect("warning", "before heading")
        self.expect("error", "below rule")

    def test_appendix(self):
        self.line(75, "Earlier work")
        self.heading(110, "Appendix B: Acknowledgments")
        self.expect("error", "new page")

    def test_word_spacing(self):
        self.line(90, "Very       large       gaps       here", x=100)
        self.expect("warning", "Stretched")

    def test_margin_and_footer(self):
        self.line(80, "Margin", x=20)
        self.line(733, "Too low")
        self.expect("error", "margins")
        self.expect("error", "touches the footer")

    def test_blank_page(self):
        self.expect("error", "Empty page")


if __name__ == "__main__":
    unittest.main()
