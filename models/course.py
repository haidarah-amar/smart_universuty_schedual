
from dataclasses import dataclass
from enum import Enum

from models.enums import AcademicYear, Major

@dataclass
class Course:

    id: int
    name: str

    academic_year: AcademicYear
    major: Major

    theory_duration: int

    practical_duration: int = 0

    practical_groups_count: int = 0

    def __post_init__(self):
        if type(self.id) is not int or self.id <= 0:
            raise ValueError("Course ID must be a positive integer.")

        if not self.name:
            raise ValueError("Course name is required.")

        if self.theory_duration not in (2, 3):
            raise ValueError(
                "Theory duration must be 2 or 3 hours."
            )

        if self.practical_duration not in (0, 2, 3):
            raise ValueError(
                "Practical duration must be 0, 2 or 3 hours."
            )

        if self.practical_groups_count < 0:
            raise ValueError(
                "Practical groups count cannot be negative."
            )

        if self.practical_duration == 0 and self.practical_groups_count > 0:
            raise ValueError(
                "Practical groups cannot exist when practical duration is 0."
            )

        if self.practical_duration > 0 and self.practical_groups_count == 0:
            raise ValueError(
                "Practical groups count must be greater than 0 "
                "when practical sessions exist."
            )
        if not isinstance(self.academic_year, AcademicYear):
            raise ValueError("Invalid academic year.")

        if not isinstance(self.major, Major):
            raise ValueError("Invalid major.")

    @property
    def has_practical_sessions(self) -> bool:
        return self.practical_duration > 0
