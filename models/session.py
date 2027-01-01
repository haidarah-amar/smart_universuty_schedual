
from dataclasses import dataclass, field

from models.enums import RoomType, SessionType , AcademicYear, Major


@dataclass
class PracticalGroup:
    
    id: int
    name: str

    academic_year: AcademicYear
    major: Major

    def __post_init__(self):
        if type(self.id) is not int or self.id <= 0:
            raise ValueError("Practical group ID must be a positive integer.")

        if not self.name:
            raise ValueError("Practical group name is required.")

        if not isinstance(self.academic_year, AcademicYear):
            raise ValueError("Invalid academic year.")

        if not isinstance(self.major, Major):
            raise ValueError("Invalid major.")


@dataclass
class Session:
    
    id: int
    course_id: int

    session_type: SessionType

    required_room_type: RoomType

    duration: int

    student_group_ids: set[int] = field(default_factory=set)

    eligible_teacher_ids: list[int] = field(default_factory=list)

    def __post_init__(self):
        if type(self.id) is not int or self.id <= 0:
            raise ValueError("Session ID must be a positive integer.")

        if type(self.course_id) is not int or self.course_id <= 0:
            raise ValueError("Course ID must be a positive integer.")
        
        if not isinstance(self.session_type, SessionType):
            raise ValueError("Invalid session type.")

        if not isinstance(self.required_room_type, RoomType):
            raise ValueError("Invalid room type.")

        if self.duration not in (2, 3):
            raise ValueError("Session duration must be 2 or 3 hours.")

        if not self.student_group_ids:
            raise ValueError(
                "A session must have at least one attending student group."
            )

        for group_id in self.student_group_ids:
            if type(group_id) is not int or group_id <= 0:
                raise ValueError("Student group IDs must be positive integers.")

        if not self.eligible_teacher_ids:
            raise ValueError(
                "At least one eligible teacher must be specified."
            )

        for teacher_id in self.eligible_teacher_ids :
            if type(teacher_id) is not int or teacher_id <= 0:
                raise ValueError("Teacher IDs must be positive integers.")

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
        if not isinstance(self.student_group_ids, set):
            raise ValueError("student_group_ids must be a set.")

        if not isinstance(self.eligible_teacher_ids, list):
            raise ValueError("eligible_teacher_ids must be a list.")

    @property
    def is_theoretical(self) -> bool:
        return self.session_type == SessionType.THEORY

    @property
    def is_practical(self) -> bool:
        return self.session_type == SessionType.PRACTICAL
