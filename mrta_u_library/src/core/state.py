import numpy as np
from typing import *

# Definimos los posibles valores de los robots y tareas
possible_robot_states = {
    'available': 0,
    'busy': 1,
    'exhausted': 2,
    'waiting': 4,
    'finisihed': 5,
    'recharging': 6
}

pssible_task_states = {
    'uncompleted': 0,
    'assigned': 1,
    'completed': 2,
    'waiting': 3,
    'failed': 4
}

'''
Ejemplo de un estado de la simulación:
{
    'robots_states': {
        robot_1: 'available',
        robot_2: 'busy',
        robot_3: 'exhausted'
    },
    'task_states': {
        task_1: 'uncompleted',
        task_2: 'assigned',
        task_3: 'completed'
    },
    'time': 10.0,
    'step': 5,
    'budget': 100.0
}
'''

class State:
    """
    Clase simple que representa el estado de la simulación en un momento dado.
    """
    def __init__(self, id: int, robots: List[object], tasks: List[object],
                  time: float, step: int, budget: float = 0.0):
        self.id = id
        self.robots = robots
        self.tasks = tasks
        self.time = time
        self.step = step
        self.budget = budget

    def is_finished(self) -> bool:
        """
        Verifica si el estado de la simulación ha terminado.
        """
        budget_bool= self.budget > 0
        task_bool = all(state == 'completed' for state in self.tasks.states)
        robot_bool = all(state == 'finished' or state == 'exhausted' for state in self.robots.states)

        return budget_bool and task_bool and robot_bool
    
    def print(self) -> None:
        """
        Imprime el estado actual de la simulación.
        """
        print(f"STATE ID: {self.id} | Time: {self.time} | Step: {self.step} | Budget: {self.budget}")
        print("Robots:")
        for robot in self.robots:
            print(f"  Robot {robot.id}: State = {robot.state}, Position = {robot.position}")
        print("Tasks:")
        for task in self.tasks:
            task.print()
            print(f"  Task {task.id}: State {task.state}, Position {task.position}")

    def clone(self) -> 'State':
        """
        Clona el estado actual de la simulación.
        """
        cloned_robots = [robot.clone() for robot in self.robots]
        cloned_tasks = [task.clone() for task in self.tasks]
        cloned_stations = list(self.stations)  # Suponiendo que las estaciones son inmutables
        cloned_state = State(
            robots=cloned_robots,
            tasks=cloned_tasks,
            stations=cloned_stations,
            budget=self.budget,
            time=self.time,
            time_step=self.time_step
        )
        return cloned_state
