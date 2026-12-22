from pydantic import BaseModel
from typing import List, Optional, Any
from pydantic import Field, field_validator

class JobCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="The title of the job position")
    description: str = Field(..., min_length=1, max_length=20000)

    @field_validator("title", "description", mode="before")
    @classmethod
    def strip_text(cls, value, info):
        if isinstance(value, str):
            limit = 200 if info.field_name == "title" else 20000
            if len(value) > limit:
                raise ValueError(f"Field exceeds {limit} characters.")
            return value.strip()
        return value

class JobResponse(JobCreate):
    id: int
    model_config = {"from_attributes": True}


class MatchResponse(BaseModel):
    candidate_id: int
    filename: str
    score: float
    justification: str
    skills: list[str] | None = None
