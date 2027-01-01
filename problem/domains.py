
from models.enums import Day
from models.session import Session
from models.teacher import Teacher
from models.room import Room
from models.timetable import Timetable, Placement

from problem.constraints import ConstraintChecker


class DomainGenerator:
    
    UNIVERSITY_START_hours = 8
    UNIVERSITY_START_minutes = 30
    UNIVERSITY_END_hours = 17
    UNIVERSITY_END_minutes = 30
    SLOT_DURATION = 1

    def __init__(
        self,
        sessions: dict[int, Session],
        teachers: dict[int, Teacher],
        rooms: dict[int, Room],
        constraint_checker: ConstraintChecker
    ):
        self.sessions = sessions
        self.teachers = teachers
        self.rooms = rooms
        self.constraint_checker = constraint_checker

    
    def get_start_times(self, duration: int) -> list[int]:
    
        if duration not in (2, 3):
            raise ValueError("Session duration must be 2 or 3 hours.")

        latest_start = self.UNIVERSITY_END_hours - duration

        return list(
            range(
                self.UNIVERSITY_START_hours,
                latest_start + 1,
                self.SLOT_DURATION
            )
        )

    
    def generate_domain(self, session_id: int, timetable: Timetable | None = None ) -> list[Placement]:
        
        session = self.sessions.get(session_id)

        if session is None:
            raise ValueError(f"Unknown session ID: {session_id}")

        if timetable is None:
            timetable = Timetable()

        domain = []

        start_times = self.get_start_times(session.duration)

        eligible_teachers = []
        for teacher_id in session.eligible_teacher_ids:
            teacher = self.teachers.get(teacher_id)
            if teacher is not None:
                eligible_teachers.append(teacher)

        suitable_rooms = []
        for room in self.rooms.values():
            if room.room_type == session.required_room_type:
                suitable_rooms.append(room)

        for day in Day:

            for start_time in start_times:

                end_time = start_time + session.duration

                for teacher in eligible_teachers:

                    for room in suitable_rooms:

                        candidate = Placement(
                           session_id=session.id,
                           day=day,
                           start_time_hours=start_time,
                           start_time_minute=self.UNIVERSITY_START_minutes,
                           end_time_hours=end_time,
                           end_time_minute=self.UNIVERSITY_END_minutes,
                           room_id=room.id,
                           teacher_id=teacher.id
                        )
                        
                        if self.constraint_checker.is_valid(candidate, timetable):
                            domain.append(candidate)

        return domain

    def generate_all_domains(self, session_ids: set[int], timetable: Timetable | None = None ) -> dict[int, list[Placement]]:
        
        if timetable is None:
            timetable = Timetable()

        domains = {}

        for session_id in session_ids:
            domains[session_id] = self.generate_domain(session_id, timetable)
        
        return domains

    def has_empty_domain(self, session_ids: set[int], timetable: Timetable ) -> bool:
        
        for session_id in session_ids:

            domain = self.generate_domain(session_id, timetable)

            if not domain:
                return True

        return False
