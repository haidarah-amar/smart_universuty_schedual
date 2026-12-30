
from dataclasses import dataclass, field

from models.session import Day


@dataclass(frozen=True)
class Placement:
    """
    Represents one assignment of a session to:
    - A day
    - A start and end time
    - A room
    - A teacher
    """

    session_id: str
    day: Day

    start_time: int
    end_time: int

    room_id: str
    teacher_id: str

    def __post_init__(self):
        if not self.session_id or not self.room_id or not self.teacher_id:
            raise ValueError(
                "Session, room and teacher IDs are required."
            )

        if not (0 <= self.start_time < self.end_time <= 1440):
            raise ValueError("Invalid placement time interval.")

    @property
    def duration(self) -> int:
        return self.end_time - self.start_time

    def overlaps_with(self, other: "Placement") -> bool:
        """
        Checks whether two placements overlap in time
        on the same day.
        """

        if self.day != other.day:
            return False

        return (
            self.start_time < other.end_time
            and other.start_time < self.end_time
        )


@dataclass
class Timetable:
    """
    Represents a complete or partially constructed timetable.

    The dictionary uses session IDs as keys to guarantee
    that each session has at most one placement.
    """

    placements: dict[str, Placement] = field(default_factory=dict)

    def add_placement(self, placement: Placement) -> None:
        if placement.session_id in self.placements:
            raise ValueError(
                f"Session {placement.session_id} is already scheduled."
            )

        self.placements[placement.session_id] = placement

    def remove_placement(self, session_id: str) -> None:
        self.placements.pop(session_id, None)

    def get_placement(self, session_id: str) -> Placement | None:
        return self.placements.get(session_id)

    def is_scheduled(self, session_id: str) -> bool:
        return session_id in self.placements

    def is_complete(self, required_session_ids: set[str]) -> bool:
        return set(self.placements.keys()) == required_session_ids

    def copy(self) -> "Timetable":
        """
        Returns an independent timetable object.

        Useful when search algorithms need to preserve
        previous states.
        """

        return Timetable(placements=self.placements.copy())

    def __len__(self) -> int:
        return len(self.placements)
