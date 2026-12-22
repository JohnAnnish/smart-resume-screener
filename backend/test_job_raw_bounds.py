import unittest
from pydantic import ValidationError
from models.pydantic_models import JobCreate


class JobBoundsTests(unittest.TestCase):
    def test_valid_job_is_trimmed(self):
        job = JobCreate(title=" Engineer ", description=" Python ")
        self.assertEqual((job.title, job.description), ("Engineer", "Python"))

    def test_padded_title_is_rejected(self):
        with self.assertRaises(ValidationError):
            JobCreate(title=" " * 200 + "Engineer", description="Python")

    def test_padded_description_is_rejected(self):
        with self.assertRaises(ValidationError):
            JobCreate(title="Engineer", description=" " * 20000 + "Python")
