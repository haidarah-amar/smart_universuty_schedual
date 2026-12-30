
from dataclasses import dataclass, field
from enum import Enum



class Day(Enum):
    SUNDAY = "Sunday"
    MONDAY = "Monday"
    TUESDAY = "Tuesday"
    WEDNESDAY = "Wednesday"
    THURSDAY = "Thursday"


class SessionType(Enum):
    THEORY = "theory"
    PRACTICAL = "practical"

class RoomType(Enum):
    LECTURE_HALL = "lecture_hall"
    LAB = "lab"

@dataclass
class PracticalGroup:
    """
    Represents a practical group belonging to a student batch.
    """

    id: str
    name: str
    batch_id: str

    def __post_init__(self):
        if not self.id or not self.name or not self.batch_id:
            raise ValueError(
                "Practical group ID, name and batch ID are required."
            )


@dataclass
class Session:
    """
    Represents one individual session that must be scheduled.

    A theoretical session is attended by all practical groups
    belonging to its batch.

    A practical session is attended by its assigned group only.
    """

    id: str
    course_id: str

    session_type: SessionType

    required_room_type: RoomType

    # Duration in minutes: 120 or 180.
    duration: int

    # IDs of practical groups attending this session.
    # Theory: all groups of the batch.
    # Practical: one group.
    student_group_ids: set[str] = field(default_factory=set)

    # IDs of teachers who can teach this session.
    # One ID means a fixed teacher.
    # Multiple IDs mean a choice is possible.
    eligible_teacher_ids: list[str] = field(default_factory=list)

    def __post_init__(self):
        if not self.id or not self.course_id:
            raise ValueError("Session ID and course ID are required.")

        if self.duration not in (120, 180):
            raise ValueError("Session duration must be 120 or 180 minutes.")

        if not self.student_group_ids:
            raise ValueError(
                "A session must have at least one attending student group."
            )

        if not self.eligible_teacher_ids:
            raise ValueError(
                "At least one eligible teacher must be specified."
            )

        if len(self.eligible_teacher_ids) != len(
            set(self.eligible_teacher_ids)
        ):
            raise ValueError("Duplicate teacher IDs are not allowed.")

        if self.session_type == SessionType.THEORY:
            if self.required_room_type != RoomType.LECTURE_HALL:
                raise ValueError(
                    "Theoretical sessions require a lecture hall."
                )

        elif self.session_type == SessionType.PRACTICAL:
            if self.required_room_type != RoomType.LAB:
                raise ValueError(
                    "Practical sessions require a laboratory."
                )        
    @property
    def is_theoretical(self) -> bool:
        return self.session_type == SessionType.THEORY

    @property
    def is_practical(self) -> bool:
        return self.session_type == SessionType.PRACTICAL
