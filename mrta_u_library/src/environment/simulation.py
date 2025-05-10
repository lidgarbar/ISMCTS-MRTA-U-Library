import numpy as np
from typing import *
from ..core.interfaces import Simulation
from ..core.state import State
from ..core.robot import Robot
from ..core.task import Task
import random

from mrta_u_library.src.core.world import World
from mrta_u_library.src.core.treeNode import TreeNode

# Clase principal de simulación. Hereda de la interfaz Simulation.
class Simulation(Simulation):

    # Función principal que ejecuta la simulación completa paso a paso
    def sim(self, state: State, world: World, first: bool = True):
        while not state.is_finished():  # Continuamos mientras el estado no indique que se ha terminado
            self.run(world, state.budget, state, first)

            # Asignación de tareas a robots disponibles
            for robot in state.robots:
                if robot.state == 'available' and robot.task is None:
                    robot.task = world.assigment_policy(robot)  # Política de asignación personalizada

                # Se actualizan las acciones posibles del robot en este estado
                robot.update_actions( world,state.tasks, state.stations)

            # Intentamos completar las tareas asignadas
            for task in state.tasks:
                if world.is_task_assigned(task) and not task.is_completed():
                    success = task.completition_function(task.assigned_robot, task)
                    task.update_state(success)

            # Simulamos el movimiento de los robots y el consumo de batería
            for robot in state.robots:
                if robot.is_busy():
                    robot.move_towards_task()
                    if robot.has_completed_task():
                        robot.finish_task()
                    robot.update_battery()  # Disminuye batería según movimiento

            # Avanza el tiempo de simulación
            state.time += state.time_step

    # Ejecuta una iteración del algoritmo de búsqueda basado en árboles
    def run(self, problem: World, budget: float, state: State, first: bool = True) -> State:
        if first:
            # Inicialización de estructuras de árbol de búsqueda por robot
            self.tree: Dict[int, TreeNode] = {}
            self.root_nodes = {}

            for robot in state.robots:
                root = TreeNode(robot_id=robot.id, parent=None, action=None, level=0)
                self.tree[robot.id] = root
                self.root_nodes[robot.id] = root

        # Ejecutamos la búsqueda con los árboles actuales
        self.ejecutar_tree_search(state, self.tree, problem, budget)
        
        # Calculamos la recompensa (placeholder por ahora)
        reward = self.calcular_recompensa(state, self.tree, problem)

        # Actualizamos valores de los nodos en el árbol usando la recompensa obtenida
        for robot in state.robots:
            self.update_tree_backup(robot, self.tree, reward)

    # Ejecuta la búsqueda secuencial sobre los árboles de decisión de cada robot
    def ejecutar_tree_search(self, state: State, tree: Dict[int, TreeNode], problem: World, budget: float):
        explorados = []  # Lista de robots ya explorados en este ciclo

        while not state.is_finished() and len(explorados) < problem.num_robots:
            # Seleccionamos el siguiente robot con menor tiempo de disponibilidad
            robots = [robot for robot in state.robots if robot.id not in explorados]
            robot = min(robots, key=lambda r: r.next_time_available())
            explorados.append(robot.id)

            current_node = self.tree[robot.id]

            if current_node.is_leaf():
                # Nodo hoja: se selecciona la mejor acción disponible
                if robot.actions:
                    best_action = max(
                        robot.actions,
                        key=lambda a: 0 if a not in current_node.children
                        else current_node.children[a].value / current_node.children[a].visits
                    )

                    # Se expande el árbol creando un nuevo hijo con la acción seleccionada
                    new_node = TreeNode(
                        robot_id=robot.id,
                        parent=current_node,
                        action=best_action,
                        level=current_node.level + 1
                    )
                    current_node.add_child(best_action, new_node)
            else:
                # Nodo interno: seleccionamos el mejor hijo usando UCB
                selected = current_node.best_child()
                if selected:
                    self.default_policy(selected, state, problem)  # Ejecutamos la política de simulación en el nodo seleccionado

    # Placeholder para función de recompensa, por ahora devuelve 1.0
    def calcular_recompensa(self, state: State, tree: Dict[int, TreeNode], problem: World) -> float:
        # TODO: implementar una función de recompensa más realista
        return 1.0

    # Propaga hacia atrás la recompensa por los nodos del árbol del robot
    def update_tree_backup(self, robot: Robot, tree: Dict[int, TreeNode], reward: float):
        node = tree[robot.id]
        path = node.path_from_root()
        for n in path:
            n.update(reward)  # Se actualizan estadísticas del nodo (visitas, valor medio, etc.)


def default_policy(self, node: TreeNode, state: State, problem: World) -> float:
    # Clonamos el estado para no modificar el original
    simulated_state = state.clone()

    processed = set()

    # Mientras que ele stado no haya finalizado y no hayamos mirado todos los robots 
    while not simulated_state.is_finished() and len(processed) < len(simulated_state.robots):
        # Selecciona el robot más atrasado que no ha sido procesado
        robots = [r for r in simulated_state.robots if r.id not in processed]
        if not robots:
            break

        robot = min(robots, key=lambda r: r.next_time_available())

        # Asignamos tarea actual y actualizamos sus acciones si hace falta
        if robot.state == 'available' and robot.task is None:
            robot.task = problem.assigment_policy(robot)
        robot.update_actions( problem, simulated_state.tasks,simulated_state.stations)

        if not robot.actions:
            processed.add(robot.id)
            continue

        # Selecciona una acción aleatoria y simula su ejecución actualizando el estado del robot para luego ejecutar
        action = random.choice(robot.actions)
        robot.execute(action)

        # Avanza el estado simulado un paso de tiempo
        # Actualizamos estado robot y ejecutamos
        for r in simulated_state.robots:
            if r.is_busy():
                r.move_towards_task()
                if r.has_completed_task():
                    r.finish_task()
                r.update_battery()

        # Actualizamos estado tareas
        for task in simulated_state.tasks:
            if problem.is_task_assigned(task) and not task.is_completed():
                success = task.completition_function(task.assigned_robot, task)
                task.update_state(success)

        simulated_state.time += simulated_state.time_step

    # Evaluar el estado final con una función de recompensa
    return self.calcular_recompensa(simulated_state, self.tree, problem)

