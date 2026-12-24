from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import schema, pydantic_models
from utils.upload_names import resume_display_name
from utils.pdf_parser import extract_text_from_pdf, ResumeLimitError
from services.llm_service import extract_candidate_info, score_candidate, LLMUnavailableError, is_mocked

router = APIRouter()
MAX_RESUME_BYTES = 10 * 1024 * 1024

@router.post("/jobs/", response_model=pydantic_models.JobResponse)
def create_job(job: pydantic_models.JobCreate, db: Session = Depends(get_db)):
    db_job = schema.Job(title=job.title, description=job.description)
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job

@router.get("/jobs/", response_model=list[pydantic_models.JobResponse])
def get_jobs(db: Session = Depends(get_db)):
    return db.query(schema.Job).all()

@router.post("/upload-resume/")
def upload_resume(
    job_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    job = db.query(schema.Job).filter(schema.Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    try:
        file_bytes = file.file.read(MAX_RESUME_BYTES + 1)
    finally:
        file.file.close()
    if len(file_bytes) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=413, detail="Resume exceeds the 10 MB limit")
    if not file_bytes.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="Upload a valid PDF resume")
    try:
        raw_text = extract_text_from_pdf(file_bytes)
    except ResumeLimitError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    
    if not raw_text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from PDF")

    try:
        structured_data = extract_candidate_info(raw_text)
        match_result = score_candidate(structured_data, job.description)
    except LLMUnavailableError as exc:
        raise HTTPException(status_code=503, detail='LLM service unavailable') from exc

    if is_mocked():
        # Demo output is synthetic; never insert it into the candidate ranking.
        return {"message": "Demo only; no candidate stored", "candidate_id": None,
                "score": match_result["score"], "demo_mode": True}

    db_candidate = schema.Candidate(
        filename=resume_display_name(file.filename),
        skills=structured_data.get("skills", []),
        experience=structured_data.get("experience", []),
        education=structured_data.get("education", []),
        raw_text=raw_text
    )
    db.add(db_candidate)
    db.flush()
    
    db_match = schema.Match(
        candidate_id=db_candidate.id,
        job_id=job.id,
        score=match_result.get("score", 0.0),
        justification=match_result.get("justification", "")
    )
    db.add(db_match)
    db.commit()
    
    return {
        "message": "Resume processed successfully",
        "candidate_id": db_candidate.id,
        "score": db_match.score,
        "demo_mode": False
    }

@router.get("/matches/{job_id}", response_model=list[pydantic_models.MatchResponse])
def get_matches(job_id: int, db: Session = Depends(get_db)):
    matches = db.query(schema.Match, schema.Candidate).join(
        schema.Candidate, schema.Match.candidate_id == schema.Candidate.id
    ).filter(schema.Match.job_id == job_id).order_by(schema.Match.score.desc(), schema.Match.id.asc()).all()
    
    result = []
    for match, candidate in matches:
        result.append({
            "candidate_id": candidate.id,
            "filename": candidate.filename,
            "score": match.score,
            "justification": match.justification,
            "skills": candidate.skills
        })
    return result

@router.get('/health')
def health_check():
    return {'status': 'healthy'}
