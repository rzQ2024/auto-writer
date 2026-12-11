import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from auto_writer import classify  # noqa: E402


class ClassifyTests(unittest.TestCase):
    def test_url_wins(self):
        self.assertEqual(classify("عبّي النموذج في https://example.com/r?ref=1&x=2"), "web")

    def test_arabic_web_words_with_prefix(self):
        self.assertEqual(classify("املأ الفراغات في الموقع"), "web")
        self.assertEqual(classify("عبّي الاستمارة في المتصفح"), "web")

    def test_arabic_desktop_words(self):
        self.assertEqual(classify("افتح برنامج الجرد وعبّي حقل الاسم"), "desktop")
        self.assertEqual(classify("افتح الاكسل وعبّي الخلايا الفارغة"), "desktop")

    def test_english(self):
        self.assertEqual(classify("fill the form on the website"), "web")
        self.assertEqual(classify("open Excel and fill the empty cells"), "desktop")

    def test_no_substring_false_positives(self):
        # "information" يحتوي form و"apply" يحتوي app، ولا يجب أن يُحسبا
        self.assertEqual(classify("apply the information"), "desktop")
        self.assertEqual(classify("وردت الأسماء في القائمة"), "desktop")

    def test_default_is_desktop(self):
        self.assertEqual(classify("عبّي الفراغات"), "desktop")


if __name__ == "__main__":
    unittest.main()
