import numpy as np
from typing import List, Dict

class State:
    """
    Represents the simulation state at a given point in time.
    """

    def __init__(self, id: int, robots: List[object], tasks: List[object], time: float, step: int, budget: float = 100.0, stations: List[object] = None) -> None:
        """
        Initializes the simulation state.

        :param id: Unique identifier for this state.
        :param robots: List of robot objects present in the simulation.
        :param tasks: List of task objects present in the simulation.
        :param time: Current simulation time.
        :param step: Simulation step counter.
        :param budget: Remaining simulation budget (default=100.0).
        :param stations: List of stations in the environment.
        """
        self.id = id
        self.robots = robots
        self.tasks = tasks
        self.time = time
        self.step = step
        self.budget = budget
        self.stations = stations or []

    def is_finished(self) -> bool:
        """
        Checks if the simulation has finished.

        The simulation is considered finished if all robots are either finished or exhausted.

        :return: True if simulation is finished, False otherwise.
        """
        all_robots_done = all(robot.state in ['finished', 'exhausted'] for robot in self.robots)
        return all_robots_done

    def finalizado(self) -> str:
        """
        Returns a summary of why the simulation ended and counts of robots and tasks.

        :return: Human-readable string describing the end condition and statistics.
        """
        tareas_completadas = sum(1 for task in self.tasks if task.state == 'completed')
        tareas_caducadas = sum(1 for task in self.tasks if task.state == 'expired')
        robots_exaustos = sum(1 for robot in self.robots if robot.state == 'exhausted') 
        robots_finalizados = sum(1 for robot in self.robots if robot.state == 'finished')

        if self.budget <= 0:
            causa = "Budget exhausted"
        elif all(task.state in ['completed', 'expired'] for task in self.tasks):
            causa = "No tasks remaining"
        else:
            causa = "No robots available"

        return f"{causa}: robots finished = {robots_finalizados}, robots exhausted = {robots_exaustos}, tasks completed = {tareas_completadas}, tasks expired = {tareas_caducadas}"

    def log_print(self) -> str:
        """
        Returns a human-readable summary of the current simulation state.

        :return: Formatted string describing robots and tasks.
        """
        robots = [f"  Robot {robot.id}: State = {robot.state}, Position = {robot.position}" for robot in self.robots]
        tasks = [f"  Task {task.id}: State = {task.state}, Time Completed = {task.time_completed}" for task in self.tasks]
        return f"STATE ID: {self.id} | Time: {self.time} | Step: {self.step} | Budget: {self.budget} \n Robots: {robots} \n Tasks: {tasks}"

    def print(self) -> None:
        """
        Prints the current simulation state to the console.
        """
        print(f"STATE ID: {self.id} | Time: {self.time} | Step: {self.step} | Budget: {self.budget}")
        print("Robots:")
        for robot in self.robots:
            robot.print()
        print("Tasks:")
        for task in self.tasks:
            task.print()

    def clone(self) -> 'State':
        """
        Creates a deep copy of the current state.

        :return: A new State object with copied robots, tasks, and other attributes.
        """
        cloned_robots = [robot.clone() for robot in self.robots]
        cloned_tasks = [task.clone() for task in self.tasks]

        return State(
            id=self.id,
            robots=cloned_robots,
            tasks=cloned_tasks,
            time=self.time,
            step=self.step,
            budget=self.budget,
            stations=self.stations
        )
