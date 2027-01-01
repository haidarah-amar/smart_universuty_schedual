from dataclasses import dataclass, field

from models.enums import TeacherType, Day


@dataclass(frozen=True)
class AvailableTime:

    day: Day

    start_time_hours: int
    start_time_minute: int

    end_time_hours: int
    end_time_minute: int

    def __post_init__(self):
        if not isinstance(self.day, Day):
            raise ValueError("Invalid day.")

        if (
            type(self.start_time_hours) is not int
            or type(self.end_time_hours) is not int
        ):
            raise ValueError("Time hours must be integers.")

        if (
            type(self.start_time_minute) is not int
            or type(self.end_time_minute) is not int
        ):
            raise ValueError("Time minutes must be integers.")

        if not (8 <= self.start_time_hours <= 17):
            raise ValueError("Start time hour must be between 8 and 17.")

        if not (8 <= self.end_time_hours <= 17):
            raise ValueError("End time hour must be between 8 and 17.")

        if self.start_time_minute not in (0, 30):
            raise ValueError("Start time minute must be 0 or 30.")

        if self.end_time_minute not in (0, 30):
            raise ValueError("End time minute must be 0 or 30.")

        if self.start_time_minute != self.end_time_minute:
            raise ValueError("Start and end minutes must be equal.")

        if self.start_time_hours >= self.end_time_hours:
            raise ValueError("Start time must be before end time.")

        duration = self.end_time_hours - self.start_time_hours

        if duration not in (2, 3):
            raise ValueError(
                "Availability duration must be 2 or 3 hours."
            )

    def contains(self, start: int, end: int) -> bool:
        return (
            self.start_time_hours <= start
            and end <= self.end_time_hours
        )

    def overlaps(self, start: int, end: int) -> bool:
        return (
            start < self.end_time_hours
            and self.start_time_hours < end
        )


@dataclass
class Teacher:

    id: int
    name: str
    teacher_type: TeacherType
    always_available: bool = False

    mandatory_availability: list[AvailableTime] = field(default_factory=list)
    preferred_availability: list[AvailableTime] = field(default_factory=list)

    def __post_init__(self):
        if type(self.id) is not int or self.id <= 0:
            raise ValueError("Teacher ID must be a positive integer.")

        if not self.name:
            raise ValueError("Teacher name is required.")

        if not isinstance(self.teacher_type, TeacherType):
            raise ValueError("Invalid teacher type.")

        if type(self.always_available) is not bool:
            raise ValueError("always_available must be a boolean value.")

        if not isinstance(self.mandatory_availability, list):
            raise ValueError("mandatory_availability must be a list.")

        if not isinstance(self.preferred_availability, list):
            raise ValueError("preferred_availability must be a list.")

        if not all(
            isinstance(time, AvailableTime)
            for time in self.mandatory_availability + self.preferred_availability
        ):
            raise ValueError("Availability lists must contain AvailableTime objects.")

        if self.always_available and self.mandatory_availability:
            raise ValueError(
                "An always available teacher cannot have mandatory availability restrictions."
            )

    def is_mandatorily_available(
        self,
        day: Day,
        start: int,
        end: int
    ) -> bool:

        if self.always_available:
            return True

        for time in self.mandatory_availability:
            if time.day == day and time.contains(start, end):
                return True

        return False

    def prefers_time(
        self,
        day: Day,
        start: int,
        end: int
    ) -> bool:

        for time in self.preferred_availability:
            if time.day == day and time.contains(start, end):
                return True

        return False