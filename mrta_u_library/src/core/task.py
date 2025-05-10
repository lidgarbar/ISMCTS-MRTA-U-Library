#Creamos la clase tarea que debe contener, el id, el estado, la posición, la dificultad, el número de robots necesarios,
#  el estado de la tarea y la función de completado que no tiene porque ser una función de probabilidad puede ser de otro tipo. Que sea callable
# El numero de robots necesarios puede ser un valor por defecto o no, si no se le pasa por parámetro se le asigna 1.
import numpy as np
from typing import *

class Task:
    def __init__(self, id: int, position: Tuple[float, float], difficulty: float = 1.0, num_robots: int = 1,
                 completion_function: Callable = None,time_deadline: float = 0.0) -> None:
        self.id = id
        self.position = position
        self.difficulty = difficulty
        self.num_robots = num_robots
        self.completion_function = completion_function if completion_function else lambda x: np.random.rand() < 0.5
        self.state = 'uncompleted'  # Estado inicial de la tarea
        self.assigned_robots = []
        self.completed = False
        self.time_assigned = 0.0  # Tiempo asignado a la tarea
        self.time_completed = 0.0  # Tiempo completado de la tarea
        self.time_deadline = time_deadline  # Tiempo en el que acaba la tarea

    def print(self) -> None:
        """
        Imprime el estado actual de la tarea.
        """
        print(f"TASK ID: {self.id} | Position: {self.position} | Difficulty: {self.difficulty} | State: {self.state} | "
            f"Assigned Robots: {[robot.id for robot in self.assigned_robots]} | "
            f"Time Assigned: {self.time_assigned} | Time Completed: {self.time_completed}")
