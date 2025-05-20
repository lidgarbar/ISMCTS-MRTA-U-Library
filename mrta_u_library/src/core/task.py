import numpy as np
from typing import Callable, List, Tuple, Optional

class Task:
    def __init__(self, id: int, position: Tuple[float, float], difficulty: float = 1.0,
                 num_robots: int = 1, completion_function: Callable = None,
                 time_deadline: float = 0.0, state: str= 'unassigned') -> None:
        self.id = id
        self.position = position
        self.difficulty = difficulty
        self.num_robots = num_robots
        self.completion_function = completion_function or (lambda: np.random.rand() < 0.5)
        self.state = state      
        self.assigned_robots = []
        self.time_assigned  = 0.0
        self.time_completed = 0.0
        self.time_deadline  = time_deadline


    def default_completion(self) -> bool:
        """
        Función de completado por defecto: 50% de probabilidad de éxito.
        """
        return np.random.rand() < 0.5

    def is_completed(self) -> bool:
        """
        Devuelve True si la tarea está completada.
        """
        return self.state == 'completed'

    def update_state(self, success: bool) -> None:
        """
        Actualiza el estado de la tarea en función del resultado de su ejecución.

        :param success: True si la tarea fue completada exitosamente.
        """
        if success:
            self.state = 'completed'
            self.completed = True
            self.time_completed = self.time_assigned
        else:
            self.state = 'unsassigned'
            self.completed = False
            self.time_completed = 0.0
            self.time_assigned = 0.0

    def assign_robot(self, robot) -> None:
        """
        Asigna un robot a esta tarea.

        :param robot: Objeto Robot a asignar.
        """
        if robot not in self.assigned_robots:
            self.assigned_robots.append(robot)

    def print(self) -> None:
        """
        Imprime información detallada sobre la tarea.
        """
        print(f"TASK ID: {self.id} | Position: {self.position} | Difficulty: {self.difficulty} | "
              f"State: {self.state} | Assigned Robots: {[robot.id for robot in self.assigned_robots]} | "
              f"Time Assigned: {self.time_assigned} | Time Completed: {self.time_completed} | "
              f"Deadline: {self.time_deadline}")
        
    def clone(self) -> 'Task':
        """
        Clona la tarea actual, creando una nueva instancia con los mismos atributos.
        """
        return Task(
            id=self.id,
            position=self.position,
            difficulty=self.difficulty,
            num_robots=self.num_robots,
            completion_function=self.completion_function,
            time_deadline=self.time_deadline,
            state = self.state

        )

    def update(self) -> None:
        """
        Actualiza el estado de la tarea si ha fallado

        :param time: Tiempo transcurrido.
        """
        if self.state == 'failed':
            self.state = 'unassigned'
            self.time_assigned = 0.0
            self.time_completed = 0.
