import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

from privacy import install_privacy_handlers


class ApiPrivacyTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        install_privacy_handlers(app)

        class Input(BaseModel):
            description: str = Field(max_length=3)

        @app.post("/api/jobs/")
        def create_job(job: Input):
            return {"description": job.description}

        @app.get("/health")
        def health():
            return {"status": "ok"}

        self.client = TestClient(app)

    def test_success_is_not_cacheable(self):
        response = self.client.post("/api/jobs/", json={"description": "job"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["cache-control"], "no-store")

    def test_validation_does_not_echo_private_input(self):
        response = self.client.post("/api/jobs/", json={"description": "secret job details"})
        self.assertEqual(response.status_code, 422)
        self.assertNotIn("secret job details", response.text)
        self.assertEqual(response.headers["cache-control"], "no-store")

    def test_health_unaffected(self):
        self.assertNotIn("cache-control", self.client.get("/health").headers)
