from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID

from app.core.database import get_db
from app.modules.job_postings.schema import (
    JobPostingCreate,
    JobPostingUpdate,
    JobPostingResponse,
    JobPostingListResponse,
    JobStatusEnum,
    JobSearchResponse,
)
from app.modules.job_postings.service import JobPostingService

router = APIRouter(prefix="/job-postings", tags=["Job Postings"])


def get_job_posting_service(db: Session = Depends(get_db)):
    return JobPostingService(db)


@router.post(
    "/", response_model=JobPostingResponse, status_code=status.HTTP_201_CREATED
)
def create_job_posting(
    job_data: JobPostingCreate,
    service: JobPostingService = Depends(get_job_posting_service),
):
    """Create a new job posting"""
    return service.create_job_posting(job_data)


@router.get("/", response_model=JobPostingListResponse)
def get_all_job_postings(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    include_deleted: bool = Query(False, description="Include deleted job postings"),
    service: JobPostingService = Depends(get_job_posting_service),
):
    """Get all job postings with pagination"""
    job_postings = service.get_all_job_postings(skip, limit, include_deleted)
    total = service.get_job_postings_count(include_deleted)
    return JobPostingListResponse(job_postings=job_postings, total=total)


@router.get("/search", response_model=JobSearchResponse)
def search_job_postings(
    title: Optional[str] = Query(None, description="Search by job title"),
    city_name: Optional[str] = Query(
        None, description="Search by city or location name"
    ),
    category_name: Optional[str] = Query(None, description="Search by category name"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    service: JobPostingService = Depends(get_job_posting_service),
):
    """
    Search job postings by title, city/location, and category.

    All parameters are optional and can be combined for more specific searches.
    - **title**: Partial or full job title to search for
    - **city_name**: City name or location name to filter by
    - **category_name**: Category name to filter by
    """
    return service.search_jobs(
        title=title,
        city_name=city_name,
        category_name=category_name,
        skip=skip,
        limit=limit,
    )


@router.get("/all", response_model=List[JobPostingResponse])
def get_all_job_postings_simple(
    service: JobPostingService = Depends(get_job_posting_service),
):
    """Get all job postings without pagination"""
    return service.get_all_job_postings(0, 1000, False)


@router.get("/{id}", response_model=JobPostingResponse)
def get_job_posting(
    id: UUID,
    service: JobPostingService = Depends(get_job_posting_service),
):
    """Get job posting by ID"""
    job_posting = service.get_job_posting(id)
    if not job_posting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Job posting not found"
        )
    return job_posting


@router.get("/reference/{reference_number}", response_model=JobPostingResponse)
def get_job_posting_by_reference(
    reference_number: str,
    service: JobPostingService = Depends(get_job_posting_service),
):
    """Get job posting by reference number"""
    job_posting = service.get_job_posting_by_reference_number(reference_number)
    if not job_posting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Job posting not found"
        )
    return job_posting


@router.get("/recruiter/{recruiter_id}", response_model=JobPostingListResponse)
def get_job_postings_by_recruiter(
    recruiter_id: UUID,
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    include_deleted: bool = Query(False, description="Include deleted job postings"),
    service: JobPostingService = Depends(get_job_posting_service),
):
    """Get job postings by recruiter ID with pagination"""
    job_postings = service.get_job_postings_by_recruiter(
        recruiter_id, skip, limit, include_deleted
    )
    total = service.get_job_postings_count_by_recruiter(recruiter_id, include_deleted)
    return JobPostingListResponse(job_postings=job_postings, total=total)


@router.put("/{id}", response_model=JobPostingResponse)
def update_job_posting(
    id: UUID,
    job_update: JobPostingUpdate,
    service: JobPostingService = Depends(get_job_posting_service),
):
    """Update a job posting"""
    updated_job = service.update_job_posting(id, job_update)
    if not updated_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Job posting not found"
        )
    return updated_job


@router.delete("/{id}")
def delete_job_posting(
    id: UUID,
    service: JobPostingService = Depends(get_job_posting_service),
):
    """Soft delete a job posting"""
    success = service.delete_job_posting(id)
    if success:
        return {"message": "Job posting deleted successfully"}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Job posting not found"
    )


@router.delete("/{id}/hard", status_code=status.HTTP_204_NO_CONTENT)
def hard_delete_job_posting(
    id: UUID,
    service: JobPostingService = Depends(get_job_posting_service),
):
    """Hard delete a job posting (permanent removal)"""
    success = service.hard_delete_job_posting(id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Job posting not found"
        )
