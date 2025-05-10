import numpy as np
from typing import List, Dict, Any, Callable
from .state import State
from .robot import Robot
from .task import Task
from .station import Station
from ..core.interfaces import WorldInterface


class World(WorldInterface):
    def __init__(self,
                 num_robots: int = 5, num_tasks: int = 10, num_stations: int = 2,
                 grid_size: tuple = (10, 10), task_completion: Callable = 0.8,
                 task_costs: Dict[int, float] = None, time_step: float = 1.0,
                 assignment_policy: Callable = None):
        """
        Inicializa el mundo con las configuraciones necesarias.
        """
        # Configuración del mundo
        self.grid_size = np.array(grid_size, dtype=int)
        self.task_completion = task_completion
        self.time_step = time_step
        self.assignment_policy = assignment_policy

        # Generación de posiciones aleatorias para robots, tareas y estaciones
        robot_positions = np.random.randint(0, self.grid_size, size=(num_robots, 2))
        task_positions = np.random.randint(0, self.grid_size, size=(num_tasks, 2))
        station_positions = np.random.randint(0, self.grid_size, size=(num_stations, 2))
        task_durations = np.random.randint(1, 5, size=(num_tasks,))

        # Creación de los robots, tareas y estaciones
        self.robots = [Robot(id=i, position=tuple(robot_positions[i]), speed=10, battery=100) for i in range(num_robots)]
        self.tasks = [Task(id=i, position=tuple(task_positions[i]), time_deadline=task_durations[i],
                           difficulty=task_costs) for i in range(num_tasks)]
        self.stations = [Station(id=i, position=tuple(station_positions[i])) for i in range(num_stations)]

        # Estado inicial del mundo
        self.state = State(
            id=0,
            time=0.0,
            step=time_step,
            budget=100,
            tasks=self.tasks,
            robots=self.robots
        )

    def print(self) -> None:
        """
        Imprime el estado actual del mundo.
        """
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

    # Métodos de la interfaz
    def get_time(self) -> float:
        return self.state.time

    def is_task_assigned(self, task_id: int) -> bool:
        return self.state.is_task_assigned(task_id)

    def get_task_state(self, task_id: int) -> dict:
        return self.state.get_task_state(task_id)

    def is_agent_busy(self, agent_id: int) -> bool:
        return self.state.is_agent_busy(agent_id)

    def get_agent_state(self, agent_id: int) -> dict:
        return self.state.get_agent_state(agent_id)

    def command(self, agent_id: int, action: Any):
        if agent_id in self.state.robot_states:
            self.state.robot_states[agent_id] = action

    def get_budget(self) -> float:
        return sum(self.task_costs.values())

    def get_all_agents(self) -> List[Robot]:
        return self.robots

    def get_all_tasks(self) -> List[Task]:
        return self.tasks
    
    def get_all_stations(self) -> List[Station]:
        return self.stations

    def update_world(self):
        """Simula la evolución del mundo en un paso de tiempo."""
        self.state.time += self.time_step

        # Actualizamos los estados de las tareas
        self._update_tasks()

        # Actualizamos los estados de los robots
        self._update_robots()

    def _update_tasks(self) -> None:
        """
        Actualiza el estado de las tareas (marcar tareas completadas si se asignaron).
        """
        for task in self.tasks:
            if self.is_task_assigned(task.id) and not task.completion:
                #CAMBIAR PARA QUE UTILICE LO QUE SE LE PASE POR PARAMETRO
                success = np.random.rand() < self.task_completion
                if success:
                    self.state.task_states[task.id] = 'completed'
                    task.completion = True

    def _update_robots(self) -> None:
        """
        Actualiza el estado de los robots (movimiento y finalización de tareas).
        """
        for robot in self.robots:
            if robot.is_busy():
                robot.move_towards_task()
                if robot.has_completed_task():
                    robot.finish_task()
                    self.state.robot_states[robot.id] = 'free'

    def default_assignment_policy(self, robots: List[Robot], tasks: List[Task]) -> None:
        """Política de asignación simple que asigna tareas a robots libres."""
        for robot in robots:
            if not self.is_agent_busy(robot.id):
                for task in tasks:
                    if not self.is_task_assigned(task.id):
                        self.state.task_states[task.id] = 'assigned'
                        self.state.robot_states[robot.id] = 'busy'
                        break

    def reset_world(self) -> None:
        """
        Resetea el mundo para iniciar una nueva simulación.
        """
        self.robots.clear()
        self.tasks.clear()
        self.stations.clear()
        self.__init__(num_robots=len(self.robots), num_tasks=len(self.tasks), num_stations=len(self.stations),
                      grid_size=self.grid_size)
