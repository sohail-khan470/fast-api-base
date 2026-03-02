from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID
from app.modules.locations.schema import LocationCreate, LocationUpdate
from app.modules.locations.repository import LocationRepository
from app.modules.locations.model import Location


class LocationService:
    def __init__(self, db: Session):
        self.repo = LocationRepository(db)

    def create_location(self, location: LocationCreate) -> Location:
        """
        Create a new location
        Checks if location with same name already exists
        """
        # Check if location with same name exists
        existing_location = self.repo.get_by_name(location.location_name)
        if existing_location:
            raise ValueError(
                f"Location with name '{location.location_name}' already exists"
            )

        return self.repo.create(location)

    def get_location(self, location_id: UUID) -> Optional[Location]:
        """Get location by ID"""
        return self.repo.get_by_id(location_id)

    def get_location_by_name(self, location_name: str) -> Optional[Location]:
        """Get location by name"""
        return self.repo.get_by_name(location_name)

    def update_location(
        self, location_id: UUID, location_update: LocationUpdate
    ) -> Optional[Location]:
        """
        Update location information
        Checks for name uniqueness if name is being updated
        """
        # Check if location exists
        location = self.repo.get_by_id(location_id)
        if not location:
            return None

        # If updating location_name, check if new name already exists (and it's not the same location)
        if (
            location_update.location_name
            and location_update.location_name != location.location_name
        ):
            existing_location = self.repo.get_by_name(location_update.location_name)
            if existing_location:
                raise ValueError(
                    f"Location with name '{location_update.location_name}' already exists"
                )

        return self.repo.update(location_id, location_update)

    def delete_location(self, location_id: UUID) -> bool:
        """Hard delete a location"""
        return self.repo.delete(location_id)

    def deactivate_location(self, location_id: UUID) -> Optional[Location]:
        """Soft deactivate a location"""
        return self.repo.deactivate(location_id)

    def activate_location(self, location_id: UUID) -> Optional[Location]:
        """Activate a location"""
        return self.repo.activate(location_id)

    def get_all_locations(
        self,
        skip: int = 0,
        limit: int = 100,
        include_inactive: bool = False,
        city: Optional[str] = None,
    ) -> List[Location]:
        """Get all locations with pagination"""
        return self.repo.get_all_locations(
            skip=skip, limit=limit, include_inactive=include_inactive, city=city
        )

    def count_locations(
        self, include_inactive: bool = False, city: Optional[str] = None
    ) -> int:
        """Count total locations"""
        return self.repo.count_locations(include_inactive=include_inactive, city=city)

    def get_locations_by_city(
        self, city: str, skip: int = 0, limit: int = 100
    ) -> List[Location]:
        """Get locations filtered by city"""
        return self.repo.get_locations_by_city(city, skip, limit)

    def search_locations(
        self, search_term: str, skip: int = 0, limit: int = 100
    ) -> List[Location]:
        """Search locations by various fields"""
        return self.repo.search_locations(search_term, skip, limit)

    def get_active_locations_count(self) -> int:
        """Get count of active locations"""
        return self.repo.count_locations(include_inactive=False)

    def get_locations_summary(self) -> dict:
        """Get summary statistics about locations"""
        total_locations = self.repo.count_locations(include_inactive=True)
        active_locations = self.repo.count_locations(include_inactive=False)

        # Get unique cities count (for active locations)
        cities = self.repo.get_all_locations(include_inactive=False)
        unique_cities = len(set([loc.city for loc in cities if loc.city]))

        return {
            "total_locations": total_locations,
            "active_locations": active_locations,
            "inactive_locations": total_locations - active_locations,
            "unique_cities": unique_cities,
        }
