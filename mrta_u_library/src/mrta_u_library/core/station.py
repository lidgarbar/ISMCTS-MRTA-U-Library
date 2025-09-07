from .interfaces import StationInterface
from typing import *
from .robot import Robot

class Station(StationInterface):
    """
    Represents a charging station for robots.
    """
    
    def __init__(self, id: int, position: Tuple[float, float], state: str = 'available',
                 capacity: int = 100, recharge_function: Callable = None) -> None:
        """
        Initializes the station with its ID, position, state, and charging capacity.

        :param id: Unique identifier for the station.
        :param position: Position of the station in the space (x, y).
        :param state: Current state of the station ('available', 'occupied', etc.).
        :param capacity: Maximum charging capacity of the station.
        :param recharge_function: Function defining how a robot is recharged. Defaults to a function
                                  that sets battery to maximum capacity.
        """
        self.id = id
        self.position = position    
        self.state = state
        self.capacity = capacity
        self.recharge_function = recharge_function if recharge_function else lambda x: max(x, capacity)

    def recharge(self, robot: Robot) -> bool:
        """
        Charges the robot's battery at the station.

        :param robot: The robot to recharge.
        :return: True if the recharge was successful, False otherwise.
        """
        if robot.state == 'recharging': 
            robot.battery = 100
            return True
        return False
