import numpy as np
from typing import *
from ..core.interfaces import *
from ..core.state import State
from ..core.robot import Robot
from ..core.task import Task
from ..core.task import World
import networkx as nx


    

class Simulation(Simulation):
    def sim(self, state: State,first: bool = True):
        #TODO: Implementar la simulación para el caso de tareas de más de un robot
        """
        params:
            state: estado actual a simular.

        Simula un paso de la evolución del mundo y modifica el estado dado.
        """
        while not state.is_finished():
            
            self.run(state, state.budget, state, first)
            

            for robot in state.robots:
                if robot.state == 'available' and robot.task is None:
                    robot.task = state.get_next_task
                    (robot)
                
        

            # Actualizar los estados de las tareas, 
            # y se actualiza el estado de cada tarea en función de su estado actual y el resultado de la función de completado
            # de la tarea.          
            for task in state.tasks:
                if task.is_assigned() and not task.is_completed():
                    success = task.completition_function(self.robot, task)
                    task.update_state(success)

            # Actualizar los estados de los robots
            for robot in state.robots:
                if robot.is_busy():
                    robot.move_towards_task()
                    if robot.has_completed_task():
                        robot.finish_task()
                    robot.update_battery()
            
            # Actualizar el tiempo del estado
            state.time += state.time_step

    #TODO: Añadir el tipo de algoritmo a ejecutar (greedy, action o ismcts)
    def run(self, problem: World, budget: float, state: State, first: bool = True) -> State:
        """
        params:
            state: Estado inicial de la simulación.
            budget: Presupuesto de la simulación.
            problem: Problema a simular.
            first: Si es la primera vez que se llama a la función. Si es así, se inicializa el árbol de búsqueda.
            
        Crea primero un arbol con nodos para cada robot
        """

        if first:
            # Crea un array de nodos raíz uno por cada robot
            root_nodes = []
            for robot in state.robots:
                #TODO: Mirar que debe tener los nodos con vistas a ver la ejecucion una vez acabada (usado en el log?)
                root_nodes.append(nx.Node(robot, state.time, state.budget,0))
            # Crea un árbol de búsqueda con los nodos raíz
            trees = nx.Tree(root_nodes)
            
        while not state.is_finished():
            #TODO: Hacer las funciones de los arboles ejecutar_tree_search(), calcular_recompensas(), update_tree_backups()
            # Aplicamos el algoritmo de Tree Search para cada robot (exploracion/explotacion simulacion)
            trees = trees.ejecutar_tree_search( state, problem, budget)
            
            # Calculmaos la recompensa tras explorar el árbol
            reward = trees.calcular_recompensa(state, problem)

            # Actualiza el árbol de búsqueda con los nuevos valores 
            for robot in state.robots:
                trees.update_tree_backup(robot, state.time, state.budget,reward)
            
            
       