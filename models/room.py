
from dataclasses import dataclass, field

from models.enums import RoomType , Day

from models.teacher import AvailableTime
    
@dataclass
class Room:
    
    id: int
    name: str
    room_type: RoomType

    unavailable_times: list[AvailableTime] = field(default_factory=list)

    def __post_init__(self):
        if not self.name:
            raise ValueError("Room name is required.")
        
        if not isinstance(self.room_type, RoomType):
            raise ValueError("Invalid room type.")

        if type(self.id) is not int or self.id <= 0:
            raise ValueError("Room ID must be a positive integer.") 
        
        if not isinstance(self.unavailable_times, list):
            raise ValueError("unavailable_times must be a list of AvailableTime objects.")

        if not all(
            isinstance(time, AvailableTime)
            for time in self.unavailable_times
        ):
            raise ValueError("All unavailable times must be AvailableTime objects.")
    
    def is_available(
        self,
        day: Day,
        start: int,
        end: int
    ) -> bool:
        
        for time in self.unavailable_times:
            if time.day == day and time.overlaps(start, end):
                return False
        return True