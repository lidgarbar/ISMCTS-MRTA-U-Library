import numpy as np
from typing import List, Dict

# Definimos los posibles valores de los estados de robots y tareas
ROBOT_STATES = {
    'available': 0,
    'busy': 1,
    'exhausted': 2,
    'waiting': 4,
    'finished': 5,
    'recharging': 6
}

TASK_STATES = {
    'uncompleted': 0,
    'assigned': 1,
    'completed': 2,
    'waiting': 3,
    'failed': 4
}

class State:
    """
    Representa el estado de la simulación en un momento dado.
    """

    def __init__(
        self,
        id: int,
        robots: List[object],
        tasks: List[object],
        time: float,
        step: int,
        budget: float = 100.0
    ):
        self.id: int = id
        self.robots: List[object] = robots
        self.tasks: List[object] = tasks
        self.time: float = time
        self.step: int = step
        self.budget: float = budget

    def is_finished(self) -> bool:
        """
        Verifica si la simulación ha finalizado, ya sea por presupuesto,
        porque todas las tareas han sido completadas o todos los robots han finalizado o se han agotado.
        """
        out_of_budget = self.budget <= 0
        all_tasks_completed = all(task.state == 'completed' for task in self.tasks)
        all_robots_done = all(robot.state in ['finished', 'exhausted'] for robot in self.robots)
        print(f"Budget: {self.budget} | Tasks Completed: {all_tasks_completed} | Robots Done: {all_robots_done}")
        return out_of_budget or all_tasks_completed or all_robots_done

    def log_print(self) -> None:
        """
        Imprime un resumen legible del estado actual de la simulación.
        """
        robots=[(f"  Robot {robot.id}: State = {robot.state}, Position = {robot.position}") for robot in self.robots]
        tasks = [(f"  Task {task.id}: State = {task.state}, Position = {task.position}") for task in self.tasks]
        return (f"STATE ID: {self.id} | Time: {self.time} | Step: {self.step} | Budget: {self.budget} \n Robots: {robots} \n Tasks: {tasks}")
        
    def print(self) -> None:
        """
        Imprime el estado actual de la simulación.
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
        Retorna una copia profunda del estado actual.
        """
        cloned_robots = [robot.clone() for robot in self.robots]
        cloned_tasks = [task.clone() for task in self.tasks]

        return State(
            id=self.id,
            robots=cloned_robots,
            tasks=cloned_tasks,
            time=self.time,
            step=self.step,
            budget=self.budget
        )
