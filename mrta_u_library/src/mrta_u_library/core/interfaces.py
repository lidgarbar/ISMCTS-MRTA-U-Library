from abc import ABC, abstractmethod
from typing import List, Tuple, Optional, Any

class RobotInterface(ABC):
    @abstractmethod
    def update_availability(self, state: Any) -> None:
        """
        Updates the robot's availability based on its state and assigned task.

        :param state: The current world/state object
        :returns: None
        """
        pass

    @abstractmethod
    def next_time_available(self) -> float:
        """
        Returns the next time this robot will be available.

        :returns: float representing next available time
        """
        pass

    @abstractmethod
    def execute(self, state: Any, action: Tuple[str, Any]) -> Tuple[bool, Any]:
        """
        Executes a given action and updates the robot and world state.

        :param state: Current state of the world
        :param action: Tuple representing the action and its target
        :returns: Tuple of (success of action, updated state)
        """
        pass

    @abstractmethod
    def update_actions(self, state: Any, tasks: List[Any], stations: List[Any], battery_min: float = 30) -> None:
        """
        Updates the list of possible actions for this robot based on current state.

        :param state: Current state of the world
        :param tasks: List of tasks in the world
        :param stations: List of stations in the world
        :param battery_min: Minimum battery threshold to consider recharging
        :returns: None
        """
        pass

    @abstractmethod
    def clone(self) -> 'RobotInterface':
        """
        Creates a copy of this robot instance.

        :returns: A new RobotInterface instance
        """
        pass

class TaskInterface(ABC):
    @abstractmethod
    def update_state(self, success: bool, time: Optional[float] = None) -> None:
        """
        Updates the task state based on execution outcome.

        :param success: True if task completed successfully
        :param time: Optional time of completion
        :returns: None
        """
        pass

    @abstractmethod
    def update(self, state: Any) -> None:
        """
        Periodically updates the task (e.g., marks expired if past deadline).

        :param state: Current world/state object
        :returns: None
        """
        pass

    @abstractmethod
    def clone(self) -> 'TaskInterface':
        """
        Creates a copy of this task instance.

        :returns: A new TaskInterface instance
        """
        pass

class StationInterface(ABC):
    @abstractmethod
    def recharge(self, robot: Any) -> bool:
        """
        Recharge the battery of a given robot.

        :param robot: Robot object to be recharged
        :returns: True if recharge was successful, False otherwise
        """
        pass

class WorldInterface(ABC):
    @abstractmethod
    def get_time(self) -> float:
        """
        Returns the current simulation time.

        :returns: Current time as a float
        """
        pass

    @abstractmethod
    def get_all_agents(self) -> List[RobotInterface]:
        """
        Retrieves the list of all robots in the world.

        :returns: List of RobotInterface objects
        """
        pass

    @abstractmethod
    def get_all_tasks(self) -> List[TaskInterface]:
        """
        Retrieves the list of all tasks in the world.

        :returns: List of TaskInterface objects
        """
        pass

    @abstractmethod
    def get_all_stations(self) -> List[StationInterface]:
        """
        Retrieves the list of all stations in the world.

        :returns: List of StationInterface objects
        """
        pass

    @abstractmethod
    def default_assignment_policy(self, robot: RobotInterface, tasks: List[TaskInterface]) -> Optional[TaskInterface]:
        """
        Assigns a task to the robot if possible according to the default policy.

        :param robot: RobotInterface instance
        :param tasks: List of available TaskInterface instances
        :returns: TaskInterface instance assigned, or None
        """
        pass

    @abstractmethod
    def clone(self) -> 'WorldInterface':
        """
        Creates a copy of the world with all agents, tasks, and stations.

        :returns: A new WorldInterface instance
        """
        pass


class SimulationInterface(ABC):
    @abstractmethod
    def sim(self, state: Any) -> Any:
        """
        Simulate one step of the world and modify the given state.

        :param state: Current state of the world to be updated
        :returns: The updated state after simulation step
        """
        pass
