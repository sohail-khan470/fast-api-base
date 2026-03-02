from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID
from enum import Enum


class JobStatusEnum(str, Enum):
    """Enum representing possible job posting statuses"""

    draft = "draft"
    published = "published"
    closed = "closed"
    expired = "expired"


# ---------------------------
# CREATE
# ---------------------------
class JobPostingCreate(BaseModel):
    """Schema for creating a new job posting"""

    reference_number: str
    recruiter_id: UUID
    org_unit_id: Optional[UUID] = None
    employment_type_id: Optional[UUID] = None
    category_id: Optional[UUID] = None
    location_id: Optional[UUID] = None
    title: str
    ad_text: str
    requirement_profile: str
    contact_details_json: Optional[dict] = None
    is_open_candidate_bank: Optional[bool] = False
    status: Optional[JobStatusEnum] = JobStatusEnum.draft
    publish_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None


# ---------------------------
# UPDATE
# ---------------------------
class JobPostingUpdate(BaseModel):
    """Schema for updating a job posting"""

    reference_number: Optional[str] = None
    recruiter_id: Optional[UUID] = None
    org_unit_id: Optional[UUID] = None
    employment_type_id: Optional[UUID] = None
    category_id: Optional[UUID] = None
    location_id: Optional[UUID] = None
    title: Optional[str] = None
    ad_text: Optional[str] = None
    requirement_profile: Optional[str] = None
    contact_details_json: Optional[dict] = None
    is_open_candidate_bank: Optional[bool] = None
    status: Optional[JobStatusEnum] = None
    publish_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ---------------------------
# RESPONSE
# ---------------------------
class JobPostingResponse(BaseModel):
    """Schema for job posting response - matches JobPosting model fields"""

    job_id: UUID
    reference_number: str
    recruiter_id: UUID
    org_unit_id: Optional[UUID] = None
    employment_type_id: Optional[UUID] = None
    category_id: Optional[UUID] = None
    location_id: Optional[UUID] = None
    title: str
    ad_text: str
    requirement_profile: str
    contact_details_json: Optional[dict] = None
    is_open_candidate_bank: bool
    status: JobStatusEnum
    publish_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # allows returning SQLAlchemy objects directly


# ---------------------------
# LIST / PAGINATION
# ---------------------------
class JobPostingListResponse(BaseModel):
    job_postings: list[JobPostingResponse]
    total: int


# ---------------------------
# SEARCH
# ---------------------------
class JobSearchRequest(BaseModel):
    """Schema for job search request parameters"""

    title: Optional[str] = None
    city_name: Optional[str] = None
    category_name: Optional[str] = None


class JobSearchResponse(BaseModel):
    """Schema for job search response"""

    job_postings: list[JobPostingResponse]
    total: int
    filters_applied: JobSearchRequest
