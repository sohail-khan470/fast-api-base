# app/modules/job_postings/repository.py
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, func
from typing import Optional, List
from app.modules.job_postings.model import JobPosting
from app.modules.job_postings.schema import (
    JobPostingCreate,
    JobPostingUpdate,
    JobSearchRequest,
)
from uuid import UUID
from app.modules.categories.model import Category
from app.modules.locations.model import Location


class JobPostingRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, job_id: UUID) -> Optional[JobPosting]:
        """Get job posting by ID"""
        return self.db.query(JobPosting).filter(JobPosting.job_id == job_id).first()

    def get_by_reference_number(self, reference_number: str) -> Optional[JobPosting]:
        """Get job posting by reference number"""
        return (
            self.db.query(JobPosting)
            .filter(JobPosting.reference_number == reference_number)
            .first()
        )

    def get_all(
        self, skip: int = 0, limit: int = 100, include_deleted: bool = False
    ) -> List[JobPosting]:
        """Get all job postings with pagination"""
        query = self.db.query(JobPosting)
        if not include_deleted:
            query = query.filter(JobPosting.is_deleted == False)
        return (
            query.order_by(JobPosting.created_at.desc()).offset(skip).limit(limit).all()
        )

    def get_by_recruiter(
        self,
        recruiter_id: UUID,
        skip: int = 0,
        limit: int = 100,
        include_deleted: bool = False,
    ) -> List[JobPosting]:
        """Get job postings by recruiter ID with pagination"""
        query = self.db.query(JobPosting).filter(
            JobPosting.recruiter_id == recruiter_id
        )
        if not include_deleted:
            query = query.filter(JobPosting.is_deleted == False)
        return (
            query.order_by(JobPosting.created_at.desc()).offset(skip).limit(limit).all()
        )

    def count(self, include_deleted: bool = False) -> int:
        """Count total job postings"""
        query = self.db.query(JobPosting)
        if not include_deleted:
            query = query.filter(JobPosting.is_deleted == False)
        return query.count()

    def count_by_recruiter(
        self, recruiter_id: UUID, include_deleted: bool = False
    ) -> int:
        """Count job postings by recruiter ID"""
        query = self.db.query(JobPosting).filter(
            JobPosting.recruiter_id == recruiter_id
        )
        if not include_deleted:
            query = query.filter(JobPosting.is_deleted == False)
        return query.count()

    def create(self, job_data: JobPostingCreate) -> JobPosting:
        """Create a new job posting"""
        job_posting = JobPosting(**job_data.model_dump())
        self.db.add(job_posting)
        self.db.commit()
        self.db.refresh(job_posting)
        return job_posting

    def update(
        self, job_id: UUID, job_update: JobPostingUpdate
    ) -> Optional[JobPosting]:
        """Update a job posting"""
        job_posting = self.get_by_id(job_id)
        if not job_posting:
            return None

        update_data = job_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(job_posting, field, value)

        self.db.commit()
        self.db.refresh(job_posting)
        return job_posting

    def delete(self, job_id: UUID) -> bool:
        """Soft delete a job posting"""
        job_posting = self.get_by_id(job_id)
        if not job_posting:
            return False

        job_posting.is_deleted = True
        self.db.commit()
        self.db.refresh(job_posting)
        return True

    def hard_delete(self, job_id: UUID) -> bool:
        """Hard delete a job posting (permanent removal)"""
        job_posting = self.get_by_id(job_id)
        if not job_posting:
            return False

        self.db.delete(job_posting)
        self.db.commit()
        return True

    def search(
        self,
        title: Optional[str] = None,
        city_name: Optional[str] = None,
        category_name: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[JobPosting]:
        """
        Search job postings by title, city/location, and category
        Uses LEFT JOINs to allow partial matches
        """
        # Start with base query
        query = self.db.query(JobPosting)

        # Join with Location if city_name is provided
        if city_name:
            query = query.join(Location, JobPosting.location_id == Location.location_id)

        # Join with Category if category_name is provided
        if category_name:
            query = query.join(Category, JobPosting.category_id == Category.category_id)

        # Apply filters
        filters = [JobPosting.is_deleted == False]

        if title:
            # Case-insensitive search on job title
            filters.append(JobPosting.title.ilike(f"%{title}%"))

        if city_name:
            # Case-insensitive search on city or location name
            filters.append(
                or_(
                    Location.city.ilike(f"%{city_name}%"),
                    Location.location_name.ilike(f"%{city_name}%"),
                )
            )

        if category_name:
            # Case-insensitive search on category name
            filters.append(Category.category_name.ilike(f"%{category_name}%"))

        query = query.filter(*filters)

        # Order by creation date descending
        query = query.order_by(JobPosting.created_at.desc())

        # Apply pagination
        query = query.offset(skip).limit(limit)

        return query.all()

    def search_count(
        self,
        title: Optional[str] = None,
        city_name: Optional[str] = None,
        category_name: Optional[str] = None,
    ) -> int:
        """Count job postings matching search criteria"""
        query = self.db.query(JobPosting)

        # Join with Location if city_name is provided
        if city_name:
            query = query.join(Location, JobPosting.location_id == Location.location_id)

        # Join with Category if category_name is provided
        if category_name:
            query = query.join(Category, JobPosting.category_id == Category.category_id)

        # Apply filters
        filters = [JobPosting.is_deleted == False]

        if title:
            filters.append(JobPosting.title.ilike(f"%{title}%"))

        if city_name:
            filters.append(
                or_(
                    Location.city.ilike(f"%{city_name}%"),
                    Location.location_name.ilike(f"%{city_name}%"),
                )
            )

        if category_name:
            filters.append(Category.category_name.ilike(f"%{category_name}%"))

        query = query.filter(*filters)

        return query.count()
