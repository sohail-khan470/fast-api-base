from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID

from app.core.database import get_db
from app.modules.locations.schema import (
    LocationCreate,
    LocationResponse,
    LocationUpdate,
    LocationListResponse,
    LocationInfoResponse,
)
from app.modules.locations.service import LocationService

router = APIRouter(prefix="/locations", tags=["Locations"])


@router.post("/", response_model=LocationResponse, status_code=status.HTTP_201_CREATED)
def create_location(location: LocationCreate, db: Session = Depends(get_db)):
    """Create a new location"""
    service = LocationService(db)
    try:
        return service.create_location(location)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/", response_model=LocationListResponse)
def get_locations(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    include_inactive: bool = Query(False),
    city: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Get all locations with pagination"""
    service = LocationService(db)
    locations = service.get_all_locations(
        skip=skip, limit=limit, include_inactive=include_inactive, city=city
    )
    total = service.count_locations(include_inactive=include_inactive, city=city)

    return {"locations": locations, "total": total, "skip": skip, "limit": limit}


@router.get("/search", response_model=list[LocationResponse])
def search_locations(
    q: str = Query(..., min_length=2),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Search locations by name, address, city, or postal code"""
    service = LocationService(db)
    return service.search_locations(q, skip, limit)


@router.get("/summary", response_model=dict)
def get_locations_summary(db: Session = Depends(get_db)):
    """Get summary statistics about locations"""
    service = LocationService(db)
    return service.get_locations_summary()


@router.get("/by-city/{city}", response_model=list[LocationInfoResponse])
def get_locations_by_city(
    city: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Get locations filtered by city"""
    service = LocationService(db)
    return service.get_locations_by_city(city, skip, limit)


@router.get("/{location_id}", response_model=LocationResponse)
def get_location(location_id: UUID, db: Session = Depends(get_db)):
    """Get location by ID"""
    service = LocationService(db)
    location = service.get_location(location_id)
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Location not found"
        )
    return location


@router.put("/{location_id}", response_model=LocationResponse)
def update_location(
    location_id: UUID, location_update: LocationUpdate, db: Session = Depends(get_db)
):
    """Update location information"""
    service = LocationService(db)
    try:
        location = service.update_location(location_id, location_update)
        if not location:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Location not found"
            )
        return location
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch("/{location_id}/deactivate", response_model=LocationResponse)
def deactivate_location(location_id: UUID, db: Session = Depends(get_db)):
    """Deactivate a location"""
    service = LocationService(db)
    location = service.deactivate_location(location_id)
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Location not found"
        )
    return location


@router.patch("/{location_id}/activate", response_model=LocationResponse)
def activate_location(location_id: UUID, db: Session = Depends(get_db)):
    """Activate a location"""
    service = LocationService(db)
    location = service.activate_location(location_id)
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Location not found"
        )
    return location


@router.delete("/{location_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_location(location_id: UUID, db: Session = Depends(get_db)):
    """Hard delete a location"""
    service = LocationService(db)
    deleted = service.delete_location(location_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Location not found"
        )
    return None
