"""Browser origin allowlist for the local dashboard."""
import os

DEFAULT_ORIGINS = "http://localhost:8080,http://127.0.0.1:8080,http://localhost:5500,http://127.0.0.1:5500"


def allowed_origins():
    """Read explicit origins; never allow wildcard or opaque file origins."""
    values = os.getenv("CORS_ORIGINS", DEFAULT_ORIGINS)
    return list(dict.fromkeys(
        origin.strip()
        for origin in values.split(",")
        if origin.strip() and origin.strip() not in {"*", "null"}
    ))
