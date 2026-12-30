
from dataclasses import dataclass
from enum import Enum


class AcademicYear(Enum):
    FOURTH = 4
    FIFTH = 5


class Major(Enum):
    AI = "Artificial Intelligence"
    SOFTWARE = "Software Engineering"
    NETWORKS = "Computer Networks"


@dataclass
class Course:
    """
    Represents a university course.

    Each course belongs to one academic batch.
    It has one theoretical lecture and may have
    practical sessions for multiple practical groups.
    """

    id: str
    name: str

    academic_year: AcademicYear
    major: Major

    # Identifies the students attending this course.
    # Example: FOURTH_AI
    batch_id: str

    # Duration in minutes.
    theory_duration: int

    # None means the course has no practical sessions.
    practical_duration: int | None = None

    # Number of practical groups that need separate sessions.
    practical_groups_count: int = 0

    def __post_init__(self):
        if not self.id or not self.name or not self.batch_id:
            raise ValueError("Course ID, name and batch ID are required.")

        if self.theory_duration not in (120, 180):
            raise ValueError("Theory duration must be 120 or 180 minutes.")

        if self.practical_duration is not None:
            if self.practical_duration not in (120, 180):
                raise ValueError(
                    "Practical duration must be 120 or 180 minutes."
                )

        if self.practical_groups_count < 0:
            raise ValueError("Practical groups count cannot be negative.")

        if self.practical_groups_count > 0 and self.practical_duration is None:
            raise ValueError(
                "Practical duration is required when practical groups exist."
            )

    @property
    def has_practical_sessions(self) -> bool:
        return self.practical_groups_count > 0
