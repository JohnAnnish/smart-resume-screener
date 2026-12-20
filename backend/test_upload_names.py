import unittest

from utils.upload_names import resume_display_name


class UploadNameTests(unittest.TestCase):
    def test_removes_windows_and_posix_directories(self):
        self.assertEqual(resume_display_name(r"C:\Users\Private\resume.pdf"), "resume.pdf")
        self.assertEqual(resume_display_name("/home/private/application.pdf"), "application.pdf")

    def test_empty_or_unusable_names_use_generic_label(self):
        for name in (None, "", " ", "..", "\x00"):
            with self.subTest(name=name):
                self.assertEqual(resume_display_name(name), "resume.pdf")

    def test_long_name_keeps_pdf_suffix(self):
        name = resume_display_name("a" * 300 + ".PDF")
        self.assertEqual(len(name), 255)
        self.assertTrue(name.endswith(".PDF"))

    def test_display_name_removes_control_characters(self):
        self.assertEqual(resume_display_name("candidate\nname.pdf"), "candidatename.pdf")
