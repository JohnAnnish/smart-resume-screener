# Smart Resume Screener

An intelligent AI-powered resume screening system that parses PDF resumes, extracts structured data, and scores candidates against job descriptions using Large Language Models (LLMs).

## 🚀 Features

- **PDF Parsing**: High-fidelity text extraction from candidate resumes.
- **AI Data Extraction**: Uses LLMs to pull structured skills, experience, and education from raw text.
- **Semantic Matching**: Compares extracted candidate profiles against Job Descriptions (JDs) and provides a 1-10 match score with a detailed justification.
- **Clean Dashboard**: A lightweight frontend to manage jobs, upload resumes, and view shortlisted candidates.

## 🏗️ Architecture

The project strictly follows a clean architecture model separating the API, AI services, and frontend interface:

- **Backend**: Python + FastAPI (Provides highly scalable async endpoints and automatic Swagger documentation).
- **Database**: SQLite via SQLAlchemy (Zero setup required, stores parsed resumes and match scores).
- **LLM Integration**: OpenAI API (Handles extraction and semantic matching).
- **Frontend**: Vanilla HTML/JS + TailwindCSS (Zero build steps required, highly lightweight).

## 🧠 LLM Usage & Prompts

This project uses a two-step LLM pipeline. Resume and job text are passed as separate untrusted data messages; outputs are advisory and require human review. Only job-relevant qualifications should inform scoring.

### 1. Extraction Prompt (Structured Data)
```text
You are an expert HR assistant. Extract the following information from the provided resume text.
Return ONLY valid JSON with the keys: 'skills' (array of strings), 'experience' (array of objects with title, company, duration), and 'education' (array of objects).

Resume Text:
{text}
```

### 2. Scoring Prompt (Semantic Matching)
```text
Compare the following resume with this job description and rate fit on 1-10 with justification.
Return ONLY valid JSON with the keys: 'score' (number between 1 and 10), and 'justification' (string, 2-3 sentences).

Job Description:
{job_description}

Resume Info:
{json_candidate_info}
```

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.9+
- An OpenAI API Key (Optional but recommended for full functionality. If no key is provided, a clearly labeled demo returns an example score without saving a candidate).

### 1. Clone & Setup Backend
```bash
# Create a virtual environment (optional but recommended)
python -m venv venv

# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

# Navigate to backend and install dependencies
cd backend
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### 2. Run the Backend API
```bash
# Inside the backend folder
uvicorn main:app --reload
```
*The API will start at `http://127.0.0.1:8000`. You can view the automatic API docs at `http://127.0.0.1:8000/docs` and check service health at `http://127.0.0.1:8000/health`.*

### 3. Run the Frontend
Because the frontend is built with vanilla HTML/JS, it requires **no build step**.
Run `python -m http.server 8080` inside the frontend directory, then open `http://127.0.0.1:8080`. Opening the file directly is no longer supported by the default browser origin policy. Configure `CORS_ORIGINS` as a comma-separated backend environment variable for other dashboard origins. CORS is not authentication: run this service privately and restrict network access to resume data.

## ✅ Assignment Submission Compliance
- **No extra modules**: The frontend requires no `node_modules` or build artifacts.
- **No sensitive files**: `.gitignore` ensures `.env` and `__pycache__` are never committed.
- **Minimal Dependencies**: Only standard Python ML/API libraries used.
- **Main Branch**: Ready to be pushed directly to `main`.

## Changelog

### 2026-12-09
- Documented the existing 10 MB PDF upload limit, PDF signature validation and atomic candidate/match persistence.
- Job creation trims whitespace and rejects blank titles/descriptions, titles over 200 characters and descriptions over 20,000 characters (HTTP 422).
- Resume uploads use a synchronous FastAPI handler so blocking PDF parsing, database operations and LLM calls run in the worker thread pool.
- Live LLM scoring validates finite numeric scores in the 1–10 range and nonblank justifications; invalid responses originally used an error fallback, replaced by explicit failure handling below.
- PDF extraction joins page text efficiently and logs a generic parsing warning instead of potentially sensitive exception details.

### 2026-12-11
- Fixed invalid dashboard JavaScript and render resume filenames, justifications and extracted skills as plain text rather than HTML, preventing markup injection.
- Job creation and listing now return typed job objects with IDs. The match list has a typed response including extracted skills, and ties are ordered by match ID.
- Load backend `.env` before initializing the OpenAI client. Missing or placeholder keys still enable demo mode; a configured client that cannot initialize now fails explicitly instead of generating fictional results. The API maps that failure to HTTP 503.
- Reject malformed LLM extraction output and return HTTP 503 for failed extraction/scoring instead of storing an empty candidate or artificial zero score. Existing demo mode remains available for missing/placeholder keys.

### 2026-12-16
- Prevent stale match requests from overwriting the selected job's dashboard. Retain the selected job on list refresh, display failed API requests, and add an offline Node regression test (`node --test frontend/app.test.cjs`).
- Separate LLM instructions from resume and job-description data, discourage invented qualifications and irrelevant personal attributes, and clarify that scores require human review. Added mocked prompt-boundary regression tests.

### 2026-12-18
- Keep only the three documented extraction fields, preventing unexpected top-level provider data from propagating; add a mocked regression test.

### 2026-12-19
- Restrict browser CORS to explicit dashboard origins and disable cross-origin credentials; serve the local frontend over HTTP instead of file URLs. Added configuration and preflight regression tests.
- Bound PDF processing to 100 pages and 50,000 extracted characters (including separators), in addition to the existing 10 MB upload cap. Oversized documents return HTTP 413 rather than sending truncated text to the LLM. Added PDF parser regression tests.

### 2026-12-20
- Return non-cacheable API responses and generic validation errors, preventing submitted job/resume fields from being echoed by validation. Added FastAPI privacy tests; these safeguards do not replace authentication.
- Store only a sanitized, bounded upload display name, stripping client filesystem paths and control characters; use `resume.pdf` for missing or unusable names. Added filename regression tests.

### 2026-12-22
- Check raw title and description sizes before trimming, preventing whitespace padding from bypassing existing job field bounds.
- Set a 30-second per-request OpenAI timeout and at most two SDK retries, preventing excessive default waits on unresponsive providers.
- Bound model-produced skill and record counts and text lengths, trim duplicate skills, and retain only documented job-related experience and education fields before scoring.

### 2026-12-24
- Label demo-mode upload responses explicitly and do not save synthetic demo candidates or scores to the database. Existing records remain unchanged.
- Reject provider scoring justifications exceeding 4,000 characters rather than storing unbounded generated text.
- Reject empty or oversized resumes in the frontend before upload, prevent concurrent duplicate submissions, and retain the selected file when the request fails.

### 2026-12-26
- Normalize the configured OpenAI key before demo-mode detection, so whitespace-only and case/space-varied placeholder values consistently select the documented demo path rather than attempting a provider call. Added isolated environment regression tests (`cd backend && python -m unittest test_mock_credential_detection -v`).
