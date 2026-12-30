
from dataclasses import dataclass, field

from models.timetable import Timetable, Placement


@dataclass
class SearchState:
    """
    Represents one state in the search space.

    A state contains:
    - The current partial timetable.
    - IDs of sessions that have not been scheduled yet.
    - The accumulated path cost (used by UCS).
    """

    timetable: Timetable

    remaining_session_ids: set[str]

    path_cost: float = 0.0

    @classmethod
    def initial_state(cls, session_ids: set[str]) -> "SearchState":
        """
        Creates the initial search state.

        Initially:
        - No sessions are scheduled.
        - All sessions remain unassigned.
        - The path cost is zero.
        """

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
        """
        A goal state is reached when all sessions are scheduled.
        """

        return len(self.remaining_session_ids) == 0

    def contains_session(self, session_id: str) -> bool:
        return self.timetable.is_scheduled(session_id)

    def apply_placement(
        self,
        placement: Placement,
        transition_cost: float = 0.0
    ) -> "SearchState":
        """
        Creates a new state by assigning one session.

        The original state remains unchanged.
        This is useful for DFS and UCS because each search
        branch gets an independent state.
        """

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
        """
        Returns a hashable representation of the state.

        Can be used later for detecting duplicate states.
        """

        assignments = tuple(
            sorted(
                (
                    p.session_id,
                    p.day.value,
                    p.start_time,
                    p.end_time,
                    p.room_id,
                    p.teacher_id
                )
                for p in self.timetable.placements.values()
            )
        )

        return assignments

    def __str__(self) -> str:
        return (
            f"SearchState("
            f"scheduled={self.scheduled_count}, "
            f"remaining={len(self.remaining_session_ids)}, "
            f"cost={self.path_cost})"
        )
