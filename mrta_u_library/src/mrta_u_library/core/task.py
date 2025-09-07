import numpy as np
from typing import Callable, List, Tuple, Optional
import logging
from .interfaces import TaskInterface

class Task(TaskInterface):
    """
    Represents a task in the simulation, including its position, difficulty, required robots,
    deadlines, and completion state.
    """
    
    def __init__(self, id: int, position: Tuple[float, float], difficulty: float = 1.0,
                 num_robots: int = 1, completion_function: Callable = None,
                 time_deadline: float = 100.0, state: str= 'unassigned') -> None:
        """
        Initializes a task with its properties.

        :param id: Unique identifier for the task.
        :param position: Position of the task in the space (x, y).
        :param difficulty: Difficulty level of the task (affects completion probability or cost).
        :param num_robots: Number of robots required to execute the task.
        :param completion_function: Function that determines if the task is successfully completed.
        :param time_deadline: Time by which the task should be completed.
        :param state: Initial state of the task ('unassigned', 'assigned', 'completed', 'expired').
        """
        self.id = id
        self.position = position
        self.difficulty = difficulty
        self.num_robots = num_robots
        self.completion_function = completion_function or (lambda: np.random.rand() < 0.5)
        self.state = state
        self.assigned_robots = []
        self.time_assigned  = None
        self.time_completed = None
        self.time_deadline  = time_deadline
        self.completed = False
        # optional: store expected outcome sampled at assignment/execution
        self._expected_outcome = None

    def update_state(self, success: bool, time: Optional[float] = None) -> None:
        """
        Updates the task state based on the outcome of execution.

        :param success: Boolean indicating if the task was successfully executed.
        :param time: Optional timestamp of completion.
        """
        if success:                         
            self.state = 'completed'        
            self.completed = True           
            if time is not None:            
                self.time_completed = time  
        else:
            self.state = 'unassigned'       
            self.completed = False          
            self.time_completed = None      
            self.time_assigned = None
            self._expected_outcome = None   

    def update(self, state) -> None:
        """
        Updates the task according to periodic checks, marking it as expired if the deadline passed.

        :param state: Current simulation state used to compare time deadlines.
        """
        if self.time_deadline < state.time and self.state != 'completed' and self.state != 'expired':
            logging.debug(f"TASK: Task {self.id} with deadline {self.time_deadline} expired at time {state.time}")
            self.state = 'expired'
            self.time_completed = None

    def print(self) -> None:
        """
        Prints a human-readable summary of the task.
        """
        print(f"TASK ID: {self.id} | Position: {self.position} | Difficulty: {self.difficulty} | "
              f"State: {self.state} | Assigned Robots: {[robot.id for robot in self.assigned_robots]} | "
              f"Time Assigned: {self.time_assigned} | Time Completed: {self.time_completed} | "
              f"Deadline: {self.time_deadline}")

    def log_print(self) -> str:
        """
        Returns a string summary of the task suitable for logging.

        :return: Formatted string of task properties.
        """
        return (f"\n\tTASK ID: {self.id} | Position: {self.position} | Difficulty: {self.difficulty} | "
                f"\n\tState: {self.state} | Assigned Robots: {[robot.id for robot in self.assigned_robots]} | "
                f"\n\tTime Assigned: {self.time_assigned} | Time Completed: {self.time_completed} | "
                f"\n\tDeadline: {self.time_deadline}")

    def clone(self) -> 'Task':
        """
        Creates a deep copy of the task, including all relevant properties.

        :return: A cloned instance of the task.
        """
        new = Task(
            id=self.id,
            position=self.position,
            difficulty=self.difficulty,
            num_robots=self.num_robots,
            completion_function=self.completion_function,
            time_deadline=self.time_deadline,
            state=self.state
        )
        new.assigned_robots = list(self.assigned_robots)
        new.time_assigned = self.time_assigned
        new.time_completed = self.time_completed
        new.completed = self.completed
        new._expected_outcome = self._expected_outcome
        return new
