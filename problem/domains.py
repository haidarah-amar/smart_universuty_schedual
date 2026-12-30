
from models.session import Session, Day
from models.teacher import Teacher
from models.room import Room
from models.room import RoomType
from models.timetable import Timetable, Placement

from problem.constraints import ConstraintChecker


class DomainGenerator:
    """
    Generates possible placements (domain values) for sessions.

    Each candidate contains:
    - Day
    - Start time
    - End time
    - Room
    - Teacher

    Invalid candidates are removed using ConstraintChecker.
    """

    UNIVERSITY_START = 8 * 60 + 30
    UNIVERSITY_END = 17 * 60 + 30
    SLOT_DURATION = 60

    def __init__(
        self,
        sessions: dict[str, Session],
        teachers: dict[str, Teacher],
        rooms: dict[str, Room],
        constraint_checker: ConstraintChecker
    ):
        self.sessions = sessions
        self.teachers = teachers
        self.rooms = rooms
        self.constraint_checker = constraint_checker

    # --------------------------------------------------------
    # Generate all possible start times
    # --------------------------------------------------------

    def get_start_times(self, duration: int) -> list[int]:
        """
        Generates hourly start times that allow the
        complete session to finish before 17:30.

        For 2-hour sessions:
        08:30 ... 15:30

        For 3-hour sessions:
        08:30 ... 14:30
        """

        if duration not in (120, 180):
            raise ValueError("Session duration must be 120 or 180.")

        latest_start = self.UNIVERSITY_END - duration

        return list(
            range(
                self.UNIVERSITY_START,
                latest_start + 1,
                self.SLOT_DURATION
            )
        )

    # --------------------------------------------------------
    # Generate domain for one session
    # --------------------------------------------------------

    def generate_domain(
        self,
        session_id: str,
        timetable: Timetable | None = None
    ) -> list[Placement]:
        """
        Generates all valid placements for one session.

        If a partial timetable is provided, candidates
        conflicting with existing placements are excluded.
        """

        session = self.sessions.get(session_id)

        if session is None:
            raise ValueError(f"Unknown session ID: {session_id}")

        if timetable is None:
            timetable = Timetable()

        domain = []

        start_times = self.get_start_times(session.duration)

        eligible_teachers = [
            self.teachers[teacher_id]
            for teacher_id in session.eligible_teacher_ids
            if teacher_id in self.teachers
        ]

        suitable_rooms = [
            room
            for room in self.rooms.values()
            if room.room_type == session.required_room_type
        ]

        for day in Day:

            for start_time in start_times:

                end_time = start_time + session.duration

                for teacher in eligible_teachers:

                    for room in suitable_rooms:

                        candidate = Placement(
                            session_id=session.id,
                            day=day,
                            start_time=start_time,
                            end_time=end_time,
                            room_id=room.id,
                            teacher_id=teacher.id
                        )

                        if self.constraint_checker.is_valid(
                            candidate,
                            timetable
                        ):
                            domain.append(candidate)

        return domain

    # --------------------------------------------------------
    # Generate domains for all remaining sessions
    # --------------------------------------------------------

    def generate_all_domains(
        self,
        session_ids: set[str],
        timetable: Timetable | None = None
    ) -> dict[str, list[Placement]]:
        """
        Returns a dictionary containing the domain
        of every requested session.
        """

        if timetable is None:
            timetable = Timetable()

        domains = {}

        for session_id in session_ids:
            domains[session_id] = self.generate_domain(
                session_id,
                timetable
            )

        return domains

    # --------------------------------------------------------
    # Check whether a session has an empty domain
    # --------------------------------------------------------

    def has_empty_domain(
        self,
        session_ids: set[str],
        timetable: Timetable
    ) -> bool:
        """
        Returns True if at least one remaining session
        has no valid placement.
        """

        for session_id in session_ids:

            domain = self.generate_domain(
                session_id,
                timetable
            )

            if not domain:
                return True

        return False
