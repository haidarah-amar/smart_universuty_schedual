
from dataclasses import dataclass, field

from models.session import Day, RoomType
from models.teacher import AvailabilityWindow


@dataclass
class Room:
    """
    Represents a lecture hall or a laboratory.

    unavailable_windows represent periods when the room
    is occupied by other university activities.
    """

    id: str
    name: str
    room_type: RoomType

    # Periods occupied by sessions belonging to other years.
    unavailable_windows: list[AvailabilityWindow] = field(
        default_factory=list
    )

    def __post_init__(self):
        if not self.id or not self.name:
            raise ValueError("Room ID and name are required.")

    def has_correct_type(self, required_type: RoomType) -> bool:
        return self.room_type == required_type

    def is_available(
        self,
        day: Day,
        start: int,
        end: int
    ) -> bool:
        """
        Checks whether the room is free from external
        university activities during the requested interval.
        """

        return not any(
            window.day == day and window.overlaps(start, end)
            for window in self.unavailable_windows
        )
