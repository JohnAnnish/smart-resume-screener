from pydantic import BaseModel
from typing import List, Optional, Any
from pydantic import Field, field_validator

class JobCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="The title of the job position")
    description: str = Field(..., min_length=1, max_length=20000)

    @field_validator("title", "description", mode="before")
    @classmethod
    def strip_text(cls, value):
        return value.strip() if isinstance(value, str) else value

class JobResponse(JobCreate):
    id: int
    model_config = {"from_attributes": True}


class MatchResponse(BaseModel):
    candidate_id: int
    filename: str
    score: float
    justification: str
    skills: list[str] | None = None
