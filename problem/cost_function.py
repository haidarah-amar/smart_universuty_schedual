
from dataclasses import dataclass, field
from models.enums import Day, SessionType

from models.session import Session
from models.teacher import Teacher
from models.timetable import Timetable, Placement


@dataclass
class CostWeights:
    
    teacher_preference_violation: float = 10.0

    late_session: float = 2.0

    additional_teacher_day: float = 8.0

    additional_student_day: float = 5.0

    practical_day_distance: float = 2.0

    teacher_room_change: float = 3.0

    daily_imbalance: float = 1.0


@dataclass
class CostFunction:
    
    sessions: dict[int, Session]
    teachers: dict[int, Teacher]
    weights: CostWeights = field(default_factory=CostWeights)

    LATE_START = 15 * 60 + 30

    DAYS_ORDER = {
        Day.SUNDAY: 0,
        Day.MONDAY: 1,
        Day.TUESDAY: 2,
        Day.WEDNESDAY: 3,
        Day.THURSDAY: 4
    }

    def _get_session(self, placement: Placement) -> Session:
        return self.sessions[placement.session_id]

    def _day_distance(self, day1: Day, day2: Day) -> int:
        return abs(
            self.DAYS_ORDER[day1] - self.DAYS_ORDER[day2]
        )

    def _teacher_placements(self, timetable: Timetable, teacher_id: int ) -> list[Placement]:

        result = []

        for placement in timetable.placements.values():
            if placement.teacher_id == teacher_id:
                result.append(placement)
        
        return result

    def _student_group_placements(self, timetable: Timetable, group_id: int ) -> list[Placement]:

        result = []

        for placement in timetable.placements.values():
            session = self._get_session(placement)

            if group_id in session.student_group_ids:
                result.append(placement)

        return result

    
    def calculate_transition_cost(self, placement: Placement, timetable: Timetable ) -> float:
        
        session = self._get_session(placement)

        cost = 0.0

        # 1. Teacher preference violation
        teacher = self.teachers[placement.teacher_id]

        if (
            teacher.preferred_availability
            and not teacher.prefers_time(
                placement.day,
                placement.start_time,
                placement.end_time
            )
        ):
            cost += self.weights.teacher_preference_violation

        # 2. Late session
        late_minutes = max(0, placement.end_time - self.LATE_START )

        cost += (
            late_minutes / 60
        ) * self.weights.late_session

        # 3. Additional working day for teacher
        existing_teacher_placements = self._teacher_placements(
            timetable,
            placement.teacher_id
        )

        teacher_already_works_this_day = False
        
        for existing in existing_teacher_placements:
            if existing.day == placement.day:
                teacher_already_works_this_day = True
                break
        
        if not teacher_already_works_this_day:
            cost += self.weights.additional_teacher_day

        # 4. Additional working day for student groups
        for group_id in session.student_group_ids:

            existing_group_placements = self._student_group_placements(
                timetable,
                group_id
            )

            group_already_works_this_day = False

            for existing in existing_group_placements:
                if existing.day == placement.day:
                    group_already_works_this_day = True
                    break

            if not group_already_works_this_day:
                cost += self.weights.additional_student_day

        # 5. Group practical sessions of the same course
        if session.session_type == SessionType.PRACTICAL:

            for existing in timetable.placements.values():

                existing_session = self._get_session(existing)

                if (
                    existing_session.course_id == session.course_id
                    and existing_session.session_type == SessionType.PRACTICAL
                ):
                    distance = self._day_distance(
                        placement.day,
                        existing.day
                    )

                    cost += (
                        distance
                        * self.weights.practical_day_distance
                    )

        # 6. Prefer the same room for a teacher's sessions
        for existing in existing_teacher_placements:

            if (
                existing.day == placement.day
                and existing.room_id != placement.room_id
            ):
                cost += self.weights.teacher_room_change

        # 7. Daily load balancing
        current_daily_load = 0
        
        for existing in timetable.placements.values():
            if existing.day ==placement.day:
                current_daily_load += 1

        # Incremental squared-load penalty.
        cost += (
            (current_daily_load + 1) ** 2
            - current_daily_load ** 2
        ) * self.weights.daily_imbalance

        return max(0.0, cost)

    
    def calculate_total_cost(self, timetable: Timetable ) -> float:
       
        cost = 0.0
        partial_timetable = Timetable()

        placements = sorted(
            timetable.placements.values(),
            key=lambda placement: placement.session_id
        )

        for placement in placements:

            cost += self.calculate_transition_cost(
                placement,
                partial_timetable
            )

            partial_timetable.add_placement(placement)

        return cost
