import unittest
from unittest.mock import patch
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient
from cors_config import allowed_origins


class CorsConfigTests(unittest.TestCase):
    def test_explicit_allowlist(self):
        with patch.dict("os.environ", {"CORS_ORIGINS": "https://dashboard.example, *, null, https://dashboard.example"}):
            self.assertEqual(allowed_origins(), ["https://dashboard.example"])

    def test_local_defaults(self):
        with patch.dict("os.environ", {}, clear=True):
            self.assertIn("http://127.0.0.1:8080", allowed_origins())

    def test_untrusted_site_preflight_denied(self):
        app = FastAPI()
        with patch.dict("os.environ", {}, clear=True):
            app.add_middleware(CORSMiddleware, allow_origins=allowed_origins(),
                               allow_methods=["GET", "POST"], allow_headers=["Content-Type"])
        client = TestClient(app)
        def preflight(origin):
            return client.options("/api/jobs/", headers={
                "Origin": origin, "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type"
            })
        self.assertEqual(preflight("http://localhost:8080").status_code, 200)
        denied = preflight("https://untrusted.example")
        self.assertEqual(denied.status_code, 400)
        self.assertNotIn("access-control-allow-origin", denied.headers)
