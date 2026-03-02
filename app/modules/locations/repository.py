from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID
from app.modules.locations.model import Location
from app.modules.locations.schema import LocationCreate, LocationUpdate


class LocationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, location: LocationCreate) -> Location:
        """Create a new location"""
        db_location = Location(
            location_name=location.location_name,
            address=location.address,
            city=location.city,
            postal_code=location.postal_code,
            is_active=location.is_active if location.is_active is not None else True,
        )
        self.db.add(db_location)
        self.db.commit()
        self.db.refresh(db_location)
        return db_location

    def get_by_id(self, location_id: UUID) -> Optional[Location]:
        """Get location by UUID location_id"""
        return (
            self.db.query(Location).filter(Location.location_id == location_id).first()
        )

    def get_by_name(self, location_name: str) -> Optional[Location]:
        """Get location by name (unique constraint)"""
        return (
            self.db.query(Location)
            .filter(Location.location_name == location_name)
            .first()
        )

    def update(
        self, location_id: UUID, location_update: LocationUpdate
    ) -> Optional[Location]:
        """Update location information"""
        location = self.get_by_id(location_id)
        if not location:
            return None

        update_data = location_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(location, field, value)

        self.db.commit()
        self.db.refresh(location)
        return location

    def delete(self, location_id: UUID) -> bool:
        """Hard delete a location"""
        location = self.get_by_id(location_id)
        if location:
            self.db.delete(location)
            self.db.commit()
            return True
        return False

    def deactivate(self, location_id: UUID) -> Optional[Location]:
        """Soft deactivate a location by setting is_active=False"""
        location = self.get_by_id(location_id)
        if location:
            location.is_active = False  # type: ignore
            self.db.commit()
            self.db.refresh(location)
        return location

    def activate(self, location_id: UUID) -> Optional[Location]:
        """Activate a location by setting is_active=True"""
        location = self.get_by_id(location_id)
        if location:
            location.is_active = True  # type: ignore
            self.db.commit()
            self.db.refresh(location)
        return location

    def get_all_locations(
        self,
        skip: int = 0,
        limit: int = 100,
        include_inactive: bool = False,
        city: Optional[str] = None,
    ) -> List[Location]:
        """Get all locations with pagination and optional filters"""
        query = self.db.query(Location)

        if not include_inactive:
            query = query.filter(Location.is_active == True)

        if city:
            query = query.filter(Location.city.ilike(f"%{city}%"))

        return query.offset(skip).limit(limit).all()

    def count_locations(
        self, include_inactive: bool = False, city: Optional[str] = None
    ) -> int:
        """Count total locations with optional filters"""
        query = self.db.query(Location)

        if not include_inactive:
            query = query.filter(Location.is_active == True)

        if city:
            query = query.filter(Location.city.ilike(f"%{city}%"))

        return query.count()

    def get_locations_by_city(
        self, city: str, skip: int = 0, limit: int = 100
    ) -> List[Location]:
        """Get locations filtered by city"""
        return (
            self.db.query(Location)
            .filter(Location.city.ilike(f"%{city}%"))
            .filter(Location.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def search_locations(
        self, search_term: str, skip: int = 0, limit: int = 100
    ) -> List[Location]:
        """Search locations by name, address, city, or postal code"""
        return (
            self.db.query(Location)
            .filter(
                (Location.location_name.ilike(f"%{search_term}%"))
                | (Location.address.ilike(f"%{search_term}%"))
                | (Location.city.ilike(f"%{search_term}%"))
                | (Location.postal_code.ilike(f"%{search_term}%"))
            )
            .filter(Location.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )
