
from dataclasses import dataclass, field

from models.enums import Day


@dataclass(frozen=True)
class Placement:
    
    session_id: int
    day: Day

    start_time_hours: int
    start_time_minute: int
    end_time_hours: int
    end_time_minute: int

    room_id: int
    teacher_id: int

    def __post_init__(self):
        if (
            type(self.session_id) is not int or self.session_id <= 0
            or type(self.room_id) is not int or self.room_id <= 0
            or type(self.teacher_id) is not int or self.teacher_id <= 0
        ):
            raise ValueError(
                "Session, room and teacher IDs must be positive integers."
            )

        if not isinstance(self.day, Day):
            raise ValueError("Invalid day.")

        if type(self.start_time_hours) is not int or type(self.end_time_hours) is not int:
            raise ValueError("Time hours must be integers.")

        if type(self.start_time_minute) is not int or type(self.end_time_minute) is not int:
            raise ValueError("Time minutes must be integers.") 
        
        if not (8 <= self.start_time_hours < self.end_time_hours <= 17 ):
            raise ValueError("Invalid placement time interval.")

        if self.start_time_minute not in (0, 30):
            raise ValueError("Start time minute must be 0 or 30.")

        if self.end_time_minute not in (0, 30):
            raise ValueError("End time minute must be 0 or 30.")
        
        if self.start_time_minute != self.end_time_minute:
            raise ValueError(
                "Start and end minutes must be equal."
            )
         
        if self.duration not in (2, 3):
            raise ValueError("Placement duration must be 2 or 3 hours.")
    
    @property
    def duration(self) -> int:
        return self.end_time_hours - self.start_time_hours

    def overlaps_with(self, other: "Placement") -> bool:
        if self.session_id == other.session_id:
            return False
        
        if self.day != other.day:
            return False

        return (
            self.start_time_hours < other.end_time_hours
            and other.start_time_hours < self.end_time_hours
        )


@dataclass
class Timetable:
    
    placements: dict[int, Placement] = field(default_factory=dict)

    def add_placement(self, placement: Placement) -> None:
        if placement.session_id in self.placements:
            raise ValueError(
                f"Session {placement.session_id} is already scheduled."
            )

        self.placements[placement.session_id] = placement

    def remove_placement(self, session_id: int) -> None:
        self.placements.pop(session_id, None)

    def get_placement(self, session_id: int) -> Placement | None:
        return self.placements.get(session_id)

    def is_scheduled(self, session_id: int) -> bool:
        return session_id in self.placements

    def is_complete(self, required_session_ids: set[int]) -> bool:
        return set(self.placements.keys()) == required_session_ids

    def copy(self) -> "Timetable":
    
        return Timetable(placements=self.placements.copy())

    def __len__(self) -> int:
        return len(self.placements)
