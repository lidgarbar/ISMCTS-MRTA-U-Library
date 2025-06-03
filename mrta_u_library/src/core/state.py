import numpy as np
from typing import List, Dict


class State:
    """
    Representa el estado de la simulación en un momento dado.
    """

    def __init__(self,id: int,robots: List[object],tasks: List[object],time: float,step: int,budget: float = 100.0,stations= List[object]) -> None:
        self.id = id
        self.robots = robots
        self.tasks = tasks
        self.time = time
        self.step = step
        self.budget = budget
        self.stations = stations

    def is_finished(self) -> bool:
        """
        Verifica si la simulación ha finalizado, ya sea por presupuesto,
        porque todas las tareas han sido completadas o todos los robots han finalizado o se han agotado.
        """
        #out_of_budget = self.budget <= 0
        #all_tasks_completed = all(task.state in ['completed', 'expired'] for task in self.tasks)
        all_robots_done = all(robot.state in ['finished', 'exhausted'] for robot in self.robots)
        #print(f"Budget: {self.budget} | Tasks Completed: {all_tasks_completed} | Robots Done: {all_robots_done}")
        return  all_robots_done

    def finalizado(self):
        
        tareas_completadas=sum(1  for task in self.tasks if task.state == 'completed')
        tareas_caducadas= sum(1  for task in self.tasks if task.state == 'expired')
        robots_exaustos=sum(1 for robot in self.robots  if robot.state == 'exhausted') 
        robots_finalizados = sum(1 for robot in self.robots  if robot.state == 'finished')
        if self.budget <= 0:
            causa= "Se acabo el budget"
        if all(task.state in ['completed', 'expired'] for task in self.tasks):
           causa= "Sin tareas que hacer"
        else:
            causa ="Sin robots que ejecutar"
        return f"{causa}: robots finalizados = {robots_finalizados} y robots exaustos = {robots_exaustos},  tareas completadas = {tareas_completadas} y tareas caducadas = {tareas_caducadas}"

    def log_print(self) -> None:
        """
        Imprime un resumen legible del estado actual de la simulación.
        """
        robots=[(f"  Robot {robot.id}: State = {robot.state}, Position = {robot.position}") for robot in self.robots]
        tasks = [(f"  Task {task.id}: State = {task.state}, Time Completed = {task.time_completed}") for task in self.tasks]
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
            budget=self.budget,
            stations=self.stations
        )
