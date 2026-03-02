# app/modules/job_postings/service.py
from sqlalchemy.orm import Session
from app.modules.job_postings.schema import (
    JobPostingCreate,
    JobPostingUpdate,
    JobPostingResponse,
    JobPostingListResponse,
    JobSearchRequest,
    JobSearchResponse,
)
from app.modules.job_postings.repository import JobPostingRepository
from uuid import UUID
from typing import Optional, List


class JobPostingService:
    def __init__(self, db: Session):
        self.repo = JobPostingRepository(db)

    def create_job_posting(self, job_data: JobPostingCreate) -> JobPostingResponse:
        """Create a new job posting"""
        job_posting = self.repo.create(job_data)
        return JobPostingResponse.model_validate(job_posting)

    def get_job_posting(self, job_id: UUID) -> Optional[JobPostingResponse]:
        """Get job posting by UUID"""
        job_posting = self.repo.get_by_id(job_id)
        if job_posting:
            return JobPostingResponse.model_validate(job_posting)
        return None

    def get_job_posting_by_reference_number(
        self, reference_number: str
    ) -> Optional[JobPostingResponse]:
        """Get job posting by reference number"""
        job_posting = self.repo.get_by_reference_number(reference_number)
        if job_posting:
            return JobPostingResponse.model_validate(job_posting)
        return None

    def get_all_job_postings(
        self, skip: int = 0, limit: int = 100, include_deleted: bool = False
    ) -> List[JobPostingResponse]:
        """Get all job postings with pagination"""
        job_postings = self.repo.get_all(skip, limit, include_deleted)
        return [JobPostingResponse.model_validate(job) for job in job_postings]

    def get_job_postings_by_recruiter(
        self,
        recruiter_id: UUID,
        skip: int = 0,
        limit: int = 100,
        include_deleted: bool = False,
    ) -> List[JobPostingResponse]:
        """Get job postings by recruiter ID with pagination"""
        job_postings = self.repo.get_by_recruiter(
            recruiter_id, skip, limit, include_deleted
        )
        return [JobPostingResponse.model_validate(job) for job in job_postings]

    def get_job_postings_count(self, include_deleted: bool = False) -> int:
        """Count total job postings"""
        return self.repo.count(include_deleted)

    def get_job_postings_count_by_recruiter(
        self, recruiter_id: UUID, include_deleted: bool = False
    ) -> int:
        """Count job postings by recruiter ID"""
        return self.repo.count_by_recruiter(recruiter_id, include_deleted)

    def update_job_posting(
        self, job_id: UUID, job_update: JobPostingUpdate
    ) -> Optional[JobPostingResponse]:
        """Update a job posting"""
        job_posting = self.repo.update(job_id, job_update)
        if job_posting:
            return JobPostingResponse.model_validate(job_posting)
        return None

    def delete_job_posting(self, job_id: UUID) -> bool:
        """Soft delete a job posting"""
        return self.repo.delete(job_id)

    def hard_delete_job_posting(self, job_id: UUID) -> bool:
        """Hard delete a job posting (permanent removal)"""
        return self.repo.hard_delete(job_id)

    def search_jobs(
        self,
        title: Optional[str] = None,
        city_name: Optional[str] = None,
        category_name: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> JobSearchResponse:
        """
        Search job postings by title, city/location, and category
        Returns matching job postings with pagination
        """
        job_postings = self.repo.search(
            title=title,
            city_name=city_name,
            category_name=category_name,
            skip=skip,
            limit=limit,
        )
        total = self.repo.search_count(
            title=title,
            city_name=city_name,
            category_name=category_name,
        )

        # Build the filters applied object
        filters_applied = JobSearchRequest(
            title=title,
            city_name=city_name,
            category_name=category_name,
        )

        return JobSearchResponse(
            job_postings=[
                JobPostingResponse.model_validate(job) for job in job_postings
            ],
            total=total,
            filters_applied=filters_applied,
        )
