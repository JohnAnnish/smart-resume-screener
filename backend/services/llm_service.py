import os
import json
import math
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).resolve().parents[1] / '.env')

class LLMUnavailableError(RuntimeError):
    pass

api_key = os.environ.get("OPENAI_API_KEY", "mock-key")
try:
    client = OpenAI(api_key=api_key)
except Exception:
    client = None

def is_mocked():
    key = os.environ.get("OPENAI_API_KEY")
    return not key or key == "your_openai_api_key_here" or key == "mock-key"

def extract_candidate_info(text: str) -> dict:
    if is_mocked():
        return {
            "skills": ["Python", "Machine Learning", "FastAPI", "React"],
            "experience": [{"title": "Software Engineer", "company": "Tech Corp", "duration": "2 years"}],
            "education": [{"degree": "B.S. Computer Science", "institution": "State University"}]
        }
        
    if client is None:
        raise LLMUnavailableError('Configured LLM client is unavailable')

    prompt = f'''
    You are an expert HR assistant. Extract the following information from the provided resume text.
    Return ONLY valid JSON with the keys: 'skills' (array of strings), 'experience' (array of objects with title, company, duration), and 'education' (array of objects).
    
    Resume Text:
    {text}
    '''
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo-0125",
            response_format={ "type": "json_object" },
            messages=[{"role": "system", "content": prompt}]
        )
        result = json.loads(response.choices[0].message.content)
        if (not isinstance(result, dict)
                or not isinstance(result.get("skills"), list)
                or not all(isinstance(skill, str) for skill in result["skills"])
                or not all(isinstance(result.get(key), list)
                           and all(isinstance(item, dict) for item in result[key])
                           for key in ("experience", "education"))):
            raise ValueError("Invalid extraction response")
        return result
    except Exception as e:
        raise LLMUnavailableError("Candidate extraction failed") from e

def score_candidate(resume_info: dict, job_description: str) -> dict:
    if is_mocked():
        return {"score": 8.5, "justification": "Mock justification: The candidate has strong Python skills matching the backend requirements, though they lack specific frontend experience."}
        
    if client is None:
        raise LLMUnavailableError('Configured LLM client is unavailable')

    prompt = f'''
    Compare the following resume with this job description and rate fit on 1-10 with justification.
    Return ONLY valid JSON with the keys: 'score' (number between 1 and 10), and 'justification' (string, 2-3 sentences).
    
    Job Description:
    {job_description}
    
    Resume Info:
    {json.dumps(resume_info)}
    '''
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo-0125",
            response_format={ "type": "json_object" },
            messages=[{"role": "system", "content": prompt}]
        )
        result = json.loads(response.choices[0].message.content)
        score = result.get("score")
        justification = result.get("justification")
        if (isinstance(score, bool) or not isinstance(score, (int, float))
                or not math.isfinite(score) or not 1 <= score <= 10
                or not isinstance(justification, str) or not justification.strip()):
            raise ValueError("Invalid scoring response")
        return {"score": float(score), "justification": justification.strip()}
    except Exception as e:
        raise LLMUnavailableError("Candidate scoring failed") from e
