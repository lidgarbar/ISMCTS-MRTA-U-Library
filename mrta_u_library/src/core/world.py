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
                 assignment_policy: Callable = None, budget: float = 100.0) -> None:
        """
        Inicializa el mundo con las configuraciones necesarias.
        """
        self.grid_size = np.array(grid_size, dtype=int)
        self.time_step = time_step
        self.num_robots = num_robots
        self.num_tasks = num_tasks
        self.num_stations = num_stations
        self.assignment_policy = assignment_policy or self.default_assignment_policy
        self.budget = budget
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
        task_durations = np.random.randint(1, 5, size=(num_tasks,))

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
            robots=self.robots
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


    def get_task_state(self, task_id: int) -> dict:
        return self.state.get_task_state(task_id)

    def is_agent_busy(self, agent: Robot) -> bool:
        return agent.state == 'busy'

    def get_agent_state(self, agent_id: int) -> dict:
        return self.state.get_agent_state(agent_id)

    def command(self, agent_id: int, action: Any):
        if agent_id in self.state.robot_states:
            self.state.robot_states[agent_id] = action

    def get_budget(self) -> float:
        return self.state.budget

    def get_all_agents(self) -> List[Robot]:
        return self.robots

    def get_all_tasks(self) -> List[Task]:
        return self.tasks

    def get_all_stations(self) -> List[Station]:
        return self.stations

    def update_world(self):
        self.state.time += self.time_step
        self._update_tasks()
        self._update_robots()

    def _update_tasks(self) -> None:
        for task in self.tasks:
            if self.is_task_assigned(task) and not task.completion:
                success = task.completion_function()
                if success:
                    self.state.task_states[task.id] = 'completed'
                    task.completion = True
                    task.state = 'completed'

    def _update_robots(self) -> None:
        for robot in self.robots:
            if self.is_agent_busy(robot):
                robot.move_towards_task()
                if robot.has_completed_task():
                    robot.finish_task()
                    robot.state = 'free'

    def default_assignment_policy(self, robot: Robot, tasks: List[Task]):
        if not self.is_agent_busy(robot):
            
            for task in tasks:
                if task.state == 'unassigned':
                    task.state = 'assigned'
                    robot.state = 'busy'
                    robot.task = task
                    return task
        
        return None
    

    def reset_world(self) -> None:
        self.__init__(
            num_robots=self.num_robots,
            num_tasks=self.num_tasks,
            num_stations=self.num_stations,
            grid_size=tuple(self.grid_size),
            task_completion=self.task_completion_function,
            task_costs=self.task_costs,
            time_step=self.time_step,
            assignment_policy=self.assignment_policy
        )
