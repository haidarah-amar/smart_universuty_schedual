
from enum import Enum


class AcademicYear(Enum):
    FOURTH = 4
    FIFTH = 5


class Major(Enum):
    AI = "Artificial Intelligence"
    SOFTWARE = "Software Engineering"
    NETWORKS = "Computer Networks"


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


class TeacherType(Enum):
    PROFESSOR = "professor"
    ENGINEER = "engineer"
