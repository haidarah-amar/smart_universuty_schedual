
from models.session import Session, Day, SessionType , RoomType
from models.teacher import Teacher
from models.room import Room
from models.timetable import Timetable, Placement


class ConstraintChecker:
    """
    Checks the six hard constraints of the timetable problem.

    A placement is accepted only if it satisfies all hard constraints.
    """

    def __init__(
        self,
        sessions: dict[str, Session],
        teachers: dict[str, Teacher],
        rooms: dict[str, Room]
    ):
        self.sessions = sessions
        self.teachers = teachers
        self.rooms = rooms

    # --------------------------------------------------------
    # General validation
    # --------------------------------------------------------

    def is_valid(
        self,
        placement: Placement,
        timetable: Timetable
    ) -> bool:
        """
        Checks whether a proposed placement is valid
        with respect to all hard constraints.
        """

        session = self.sessions.get(placement.session_id)

        if session is None:
            return False

        teacher = self.teachers.get(placement.teacher_id)
        room = self.rooms.get(placement.room_id)

        if teacher is None or room is None:
            return False

        if timetable.is_scheduled(placement.session_id):
            return False
        
        if placement.teacher_id not in session.eligible_teacher_ids:
            return False

        return (
            self.check_time_bounds(placement, session)
            and self.check_student_conflict(placement, session, timetable)
            and self.check_teacher_conflict(placement, timetable)
            and self.check_room_conflict(placement, timetable)
            and self.check_room_type(placement, session)
            and self.check_teacher_availability(placement, teacher)
            and self.check_room_availability(placement, room)
        )

    # --------------------------------------------------------
    # HC01: Student conflict
    # --------------------------------------------------------

    def check_student_conflict(
        self,
        placement: Placement,
        session: Session,
        timetable: Timetable
    ) -> bool:
        """
        Two sessions cannot overlap if they share students.

        The intersection of student_group_ids identifies
        whether the sessions have students in common.
        """

        for existing in timetable.placements.values():

            if not placement.overlaps_with(existing):
                continue

            existing_session = self.sessions.get(existing.session_id)
            
            if existing_session is None:
                return False
            
            shared_groups = (
                session.student_group_ids
                & existing_session.student_group_ids
            )

            if shared_groups:
                return False

        return True

    # --------------------------------------------------------
    # HC02: Teacher conflict
    # --------------------------------------------------------

    def check_teacher_conflict(
        self,
        placement: Placement,
        timetable: Timetable
    ) -> bool:
        """
        A teacher cannot teach two overlapping sessions.
        """

        for existing in timetable.placements.values():

            if (
                placement.teacher_id == existing.teacher_id
                and placement.overlaps_with(existing)
            ):
                return False

        return True

    # --------------------------------------------------------
    # HC03: Room conflict
    # --------------------------------------------------------

    def check_room_conflict(
        self,
        placement: Placement,
        timetable: Timetable
    ) -> bool:
        """
        A room cannot host two overlapping sessions.
        """

        for existing in timetable.placements.values():

            if (
                placement.room_id == existing.room_id
                and placement.overlaps_with(existing)
            ):
                return False

        return True

    # --------------------------------------------------------
    # HC04: Room type
    # --------------------------------------------------------

    def check_room_type(
        self,
        placement: Placement,
        session: Session
    ) -> bool:
        """
        Theoretical sessions require lecture halls.
        Practical sessions require laboratories.
        """

        room = self.rooms.get(placement.room_id)

        if room is None:
            return False

        if session.session_type == SessionType.THEORY:
            return room.room_type == RoomType.LECTURE_HALL

        if session.session_type == SessionType.PRACTICAL:
            return room.room_type == RoomType.LAB

        return False

    # --------------------------------------------------------
    # HC05: Mandatory teacher availability
    # --------------------------------------------------------

    def check_teacher_availability(
        self,
        placement: Placement,
        teacher: Teacher
    ) -> bool:
        """
        The complete session must fit inside one mandatory
        availability window.

        If mandatory availability is None, no restriction
        has been specified.
        """

        return teacher.is_mandatorily_available(
            placement.day,
            placement.start_time,
            placement.end_time
        )

    # --------------------------------------------------------
    # HC06: Room availability
    # --------------------------------------------------------

    def check_room_availability(
        self,
        placement: Placement,
        room: Room
    ) -> bool:
        """
        A room must not be occupied by other university
        activities during the proposed session.
        """

        return room.is_available(
            placement.day,
            placement.start_time,
            placement.end_time
        )

    # --------------------------------------------------------
    # Time validation
    # --------------------------------------------------------

    def check_time_bounds(
        self,
        placement: Placement,
        session: Session
    ) -> bool:
        """
        University working hours:
        08:30 - 17:30

        Sessions must start on an hourly boundary
        beginning at 08:30 and have a duration of
        exactly 2 or 3 consecutive hours.
        """

        university_start = 8 * 60 + 30
        university_end = 17 * 60 + 30

        if placement.start_time < university_start:
            return False

        if placement.end_time > university_end:
            return False

        if placement.duration != session.duration:
            return False

        # Valid starts: 08:30, 09:30, 10:30, ...
        if (placement.start_time - university_start) % 60 != 0:
            return False

        if not isinstance(placement.day, Day):
            return False

        return True

    # --------------------------------------------------------
    # Full timetable validation
    # --------------------------------------------------------

    def validate_timetable(self, timetable: Timetable) -> bool:
        """
        Validates every placement in the timetable.

        Each placement is checked against all the others.
        """

        temporary_timetable = Timetable()

        for placement in timetable.placements.values():

            if not self.is_valid(placement, temporary_timetable):
                return False

            temporary_timetable.add_placement(placement)

        return True
