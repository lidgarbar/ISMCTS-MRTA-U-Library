import numpy as np
from typing import *
from ..core.interfaces import *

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
    def __init__(self, id: int, robots: List[Robot], tasks: List[Task],
                  time: float, step: int, budget: float = 0.0):
        self.id = id
        self.robots_states = robots
        self.task_states = tasks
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
