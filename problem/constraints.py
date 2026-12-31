
from models.enums import  Day, SessionType , RoomType
from models.session import Session
from models.teacher import Teacher
from models.room import Room
from models.timetable import Timetable, Placement


class ConstraintChecker:
    
    def __init__(self, sessions: dict[int, Session], teachers: dict[int, Teacher], rooms: dict[int, Room] ):
        self.sessions = sessions
        self.teachers = teachers
        self.rooms = rooms

    
    def is_valid(self, placement: Placement, timetable: Timetable ) -> bool:
        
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

    
    def check_student_conflict(self, placement: Placement, session: Session, timetable: Timetable ) -> bool:
    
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

    
    def check_teacher_conflict(self, placement: Placement, timetable: Timetable ) -> bool:
    
        for existing in timetable.placements.values():

            if (
                placement.teacher_id == existing.teacher_id
                and placement.overlaps_with(existing)
            ):
                return False

        return True


    def check_room_conflict(self, placement: Placement, timetable: Timetable ) -> bool:
        
        for existing in timetable.placements.values():

            if (
                placement.room_id == existing.room_id
                and placement.overlaps_with(existing)
            ):
                return False

        return True

    
    def check_room_type(self, placement: Placement, session: Session ) -> bool:
       
        room = self.rooms.get(placement.room_id)

        if room is None:
            return False

        if session.session_type == SessionType.THEORY:
            return room.room_type == RoomType.LECTURE_HALL

        if session.session_type == SessionType.PRACTICAL:
            return room.room_type == RoomType.LAB

        return False

    
    def check_teacher_availability(self, placement: Placement, teacher: Teacher ) -> bool:
        
        return teacher.is_mandatorily_available(
            placement.day,
            placement.start_time,
            placement.end_time
        )

    
    def check_room_availability(self, placement: Placement, room: Room) -> bool:
       
        return room.is_available(
            placement.day,
            placement.start_time,
            placement.end_time
        )

    
    def check_time_bounds(self, placement: Placement, session: Session ) -> bool:
       
        university_start = 8 * 60 + 30
        university_end = 17 * 60 + 30

        if placement.start_time < university_start:
            return False

        if placement.end_time > university_end:
            return False

        if placement.duration != session.duration:
            return False

        if (placement.start_time - university_start) % 60 != 0:
            return False

        return True

    
    def validate_timetable(self, timetable: Timetable) -> bool:
       
        temporary_timetable = Timetable()

        for placement in timetable.placements.values():

            if not self.is_valid(placement, temporary_timetable):
                return False

            temporary_timetable.add_placement(placement)

        return True
