
from dataclasses import dataclass, field

from models.timetable import Timetable, Placement


@dataclass
class SearchState:

    timetable: Timetable

    remaining_session_ids: set[int] = field(default_factory=set)

    path_cost: float = 0.0

    @classmethod
    def initial_state(cls, session_ids: set[int]) -> "SearchState":
        
        return cls(
            timetable=Timetable(),
            remaining_session_ids=set(session_ids),
            path_cost=0.0
        )

    @property
    def scheduled_count(self) -> int:
        return len(self.timetable)

    @property
    def is_goal(self) -> bool:
        
        return len(self.remaining_session_ids) == 0

    def contains_session(self, session_id: int) -> bool:
        
        return self.timetable.is_scheduled(session_id)

    def apply_placement(self, placement: Placement, transition_cost: float = 0.0 ) -> "SearchState":
        
        if placement.session_id not in self.remaining_session_ids:
            raise ValueError(
                f"Session {placement.session_id} is not remaining."
            )

        if transition_cost < 0:
            raise ValueError("Transition cost cannot be negative.")

        new_timetable = self.timetable.copy()
        new_timetable.add_placement(placement)

        new_remaining = self.remaining_session_ids.copy()
        new_remaining.remove(placement.session_id)

        return SearchState(
            timetable=new_timetable,
            remaining_session_ids=new_remaining,
            path_cost=self.path_cost + transition_cost
        )

    def signature(self) -> tuple:
        
        assignments = []
        for placement in self.timetable.placements.values():
            assignments.append( (
                placement.session_id,
                placement.day.value,
                placement.start_time_hours,
                placement.end_time_hours,
                placement.room_id,
                placement.teacher_id
            ) )
        
        return tuple(sorted(assignments))

    def __str__(self) -> str:
        return (
            f"SearchState("
            f"scheduled={self.scheduled_count}, "
            f"remaining={len(self.remaining_session_ids)}, "
            f"cost={self.path_cost})"
        )
