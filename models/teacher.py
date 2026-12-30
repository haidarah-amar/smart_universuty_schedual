
from dataclasses import dataclass, field
from enum import Enum

from models.session import Day


class TeacherType(Enum):
    PROFESSOR = "professor"
    ENGINEER = "engineer"


@dataclass(frozen=True)
class AvailabilityWindow:
    """
    Represents a time interval on a specific day.

    Time values are minutes from midnight.
    Example:
        08:30 = 510
        12:30 = 750
    """

    day: Day
    start_time: int
    end_time: int

    def __post_init__(self):
        if not (0 <= self.start_time < self.end_time <= 1440):
            raise ValueError("Invalid availability time interval.")

    def contains(self, start: int, end: int) -> bool:
        """
        Returns True if the complete session interval
        fits inside this availability window.
        """

        return (
            self.start_time <= start
            and end <= self.end_time
        )

    def overlaps(self, start: int, end: int) -> bool:
        """
        Checks whether two time intervals overlap.
        """

        return start < self.end_time and self.start_time < end


@dataclass
class Teacher:
    """
    Represents a professor or an engineer.

    Mandatory availability is a hard constraint.
    Preferred availability is a soft constraint.
    """

    id: str
    name: str
    teacher_type: TeacherType

    # None means no mandatory restriction was specified.
    mandatory_availability: list[AvailabilityWindow] | None = None

    # Preferred periods are used by the cost function.
    preferred_availability: list[AvailabilityWindow] = field(
        default_factory=list
    )

    def __post_init__(self):
        if not self.id or not self.name:
            raise ValueError("Teacher ID and name are required.")

    def is_mandatorily_available(
        self,
        day: Day,
        start: int,
        end: int
    ) -> bool:
        """
        Checks mandatory availability.

        If no mandatory windows are specified,
        the teacher is considered available by default.
        """

        if self.mandatory_availability is None:
            return True

        return any(
            window.day == day and window.contains(start, end)
            for window in self.mandatory_availability
        )

    def prefers_time(
        self,
        day: Day,
        start: int,
        end: int
    ) -> bool:
        """
        Checks whether the session fits inside
        at least one preferred availability window.
        """

        return any(
            window.day == day and window.contains(start, end)
            for window in self.preferred_availability
        )
