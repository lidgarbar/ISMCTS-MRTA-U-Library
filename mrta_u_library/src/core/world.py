import numpy as np
from typing import List, Dict, Any, Callable, Union
from .state import State
from .robot import Robot
from .task import Task
from .station import Station
from ..core.interfaces import WorldInterface


class World(WorldInterface):
    def __init__(self,
                 num_robots: int = 5, num_tasks: int = 10, num_stations: int = 2,
                 grid_size: tuple = (10, 10), task_completion: Union[Callable[[], bool], float] = 0.8,
                 task_costs: Union[float, Dict[int, float]] = 1.0, time_step: float = 1.0,
                 assignment_policy: Callable = None, budget: float = 100.0, k1: float = 1, k2:float=0) -> None:
        self.grid_size = np.array(grid_size, dtype=int)
        self.time_step = time_step
        self.num_robots = num_robots
        self.num_tasks = num_tasks
        self.num_stations = num_stations
        self.assignment_policy = assignment_policy or self.default_assignment_policy
        self.budget = budget
        self.k1 = k1
        self.k2 = k2
        # Define función de completado de tareas
        if isinstance(task_completion, float):
            self.task_completion_function = lambda: np.random.rand() < task_completion
        else:
            self.task_completion_function = task_completion

        # Costes
        self.task_costs = task_costs if isinstance(task_costs, dict) else {i: task_costs for i in range(num_tasks)}

        # Generación de posiciones aleatorias
        robot_positions = np.random.randint(0, self.grid_size, size=(num_robots, 2))
        task_positions = np.random.randint(0, self.grid_size, size=(num_tasks, 2))
        station_positions = np.random.randint(0, self.grid_size, size=(num_stations, 2))
        task_durations = np.random.randint(1, 100, size=(num_tasks,))

        # Inicialización
        self.robots = [
            Robot(id=i, position=tuple(robot_positions[i]), speed=10, battery=100)
            for i in range(num_robots)
        ]
        self.tasks = [
            Task(
                id=i,
                position=tuple(task_positions[i]),
                time_deadline=task_durations[i],
                difficulty=self.task_costs.get(i, 1.0),
                completion_function=self.task_completion_function
            )
            for i in range(num_tasks)
        ]
        self.stations = [
            Station(id=i, position=tuple(station_positions[i]))
            for i in range(num_stations)
        ]

        self.state = State(
            id=0,
            time=0.0,
            step=time_step,
            budget=self.budget,
            tasks=self.tasks,
            robots=self.robots,
            stations=self.stations
        )

    def print(self) -> None:
        print(f"Time: {self.state.time}")
        print(f"Budget: {self.state.budget}")
        print("Robots:")
        for robot in self.robots:
            print(f"  Robot {robot.id}: Position {robot.position}, State {robot.state}")
        print("Tasks:")
        for task in self.tasks:
            print(f"  Task {task.id}: Position {task.position}, State {task.state}")
        print("Stations:")
        for station in self.stations:
            print(f"  Station {station.id}: Position {station.position}")

    def get_time(self) -> float:
        return self.state.time

    def is_task_assigned(self, t: Union[Task, int]) -> bool:
        # si te pasan el objeto Task, uso t.state, si te pasan un id, miro state interno
        if isinstance(t, Task):
            return t.state == 'assigned'
        else:
            return self.state.task_states.get(t) == 'assigned'

    def is_agent_busy(self, agent: Robot) -> bool:
        return agent.state == 'busy'

    def get_all_agents(self) -> List[Robot]:
        return self.robots

    def get_all_tasks(self) -> List[Task]:
        return self.tasks

    def get_all_stations(self) -> List[Station]:
        return self.stations

    def default_assignment_policy(self, robot: Robot, tasks: List[Task]):
        if not self.is_agent_busy(robot):
            
            for task in tasks:
                if task.state == 'unassigned':
                    task.state = 'assigned'
                    robot.state = 'busy'
                    robot.task = task
                    return task
        
        return None    
    
    def clone(self):
        """
        Clona el mundo actual, creando una nueva instancia con los mismos atributos.
        """
        return World(
            num_robots=self.num_robots,
            num_tasks=self.num_tasks,
            num_stations=self.num_stations,
            grid_size=self.grid_size,
            task_completion=self.task_completion_function,
            task_costs=self.task_costs,
            time_step=self.time_step,
            assignment_policy=self.assignment_policy,
            budget=self.budget
        )