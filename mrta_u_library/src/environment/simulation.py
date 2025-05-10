#encoding: utf-8
import numpy as np
from typing import *
import logging
import random



from ..core.interfaces import Simulation
from ..core.state import State
from ..core.robot import Robot
from ..core.task import Task
from mrta_u_library.src.core.world import World
from mrta_u_library.src.core.treeNode import TreeNode

# Configuración del logger
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler("simulation.log", mode='w'),
        logging.StreamHandler()
    ]
)

# Clase principal de simulación. Hereda de la interfaz Simulation.
class Simulation(Simulation):

    # Función principal que ejecuta la simulación completa paso a paso
    def sim(self, state: State, world: World, first: bool = True):
        logging.info("Iniciando simulación.")
        while not state.is_finished():  # Continuamos mientras el estado no indique que se ha terminado
            logging.debug(f"Presupuesto actual: {state.budget} | Tiempo: {state.time}")
            self.run(world, state.budget, state, first)

            # Asignación de tareas a robots disponibles
            for robot in state.robots:
                if robot.state == 'available' and robot.task is None:
                    robot.task = world.assignment_policy(robot, state.tasks)  # Política de asignación personalizada
                    logging.debug(f"Robot {robot.id} recibe tarea {robot.task.id if robot.task else 'None'}")

                # Se actualizan las acciones posibles del robot en este estado
                robot.update_actions(world, state.tasks, world.stations)



            # Simulamos el movimiento de los robots y el consumo de batería
            for robot in state.robots:
                if robot.is_busy():
                    robot.move_towards_task()
                    logging.debug(f"Robot {robot.id} se mueve hacia tarea {robot.task.id if robot.task else 'None'}")
                    for task in state.tasks:
                        if world.is_task_assigned(task) and not task.state== 'completed':
                            success = task.completion_function( task)
                            task.state = success
                            robot.task = task 
                            logging.debug(f"Tarea {task.id} actualizada. ¿Completada?: {task.state}")
                    if robot.has_completed_task():
                        robot.finish_task()
                        logging.info(f"Robot {robot.id} completó la tarea {robot.task.id}")

            

            # Avanza el tiempo de simulación
            state.time += world.time_step

    # Ejecuta una iteración del algoritmo de búsqueda basado en árboles
    def run(self, problem: World, budget: float, state: State, first: bool = True) -> State:
        if first:
            # Inicialización de estructuras de árbol de búsqueda por robot
            self.tree: Dict[int, TreeNode] = {}
            self.root_nodes = {}
            logging.info("Inicializando árboles de búsqueda para cada robot.")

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
            robots = [robot for robot in state.robots if robot.id not in explorados]
            robot = min(robots, key=lambda r: r.next_time_available())
            explorados.append(robot.id)

            current_node = self.tree[robot.id]
            logging.debug(f"Explorando árbol del robot {robot.id} en nivel {current_node.level}")

            if current_node.is_leaf():
                if robot.actions:
                    best_action = max(
                        robot.actions,
                        key=lambda a: 0 if a not in current_node.children
                        else current_node.children[a].value / current_node.children[a].visits
                    )
                    new_node = TreeNode(robot_id=robot.id, parent=current_node, action=best_action, level=current_node.level + 1)
                    current_node.add_child(best_action, new_node)
                    logging.debug(f"Expandido nodo hoja del robot {robot.id} con acción {best_action}")
            else:
                selected = current_node.best_child()
                if selected:
                    logging.debug(f"Ejecutando política por defecto desde nodo nivel {selected.level}")
                    self.default_policy(selected, state, problem)

    def calcular_recompensa(self, state: State, tree: Dict[int, TreeNode], problem: World) -> float:
        return 1.0  # TODO: implementar una función de recompensa más realista

    def update_tree_backup(self, robot: Robot, tree: Dict[int, TreeNode], reward: float):
        node = tree[robot.id]
        path = node.path_from_root()
        for n in path:
            n.update(reward)
        logging.debug(f"Actualizado árbol del robot {robot.id} con recompensa {reward}")

    def default_policy(self, node: TreeNode, state: State, problem: World) -> float:
        simulated_state = state.clone()
        processed = set()

        while not simulated_state.is_finished() and len(processed) < len(simulated_state.robots):
            robots = [r for r in simulated_state.robots if r.id not in processed]
            if not robots:
                break
            robot = min(robots, key=lambda r: r.next_time_available())

            if robot.state == 'available' and robot.task is None:
                robot.task = problem.assigment_policy(robot)
            robot.update_actions(problem, simulated_state.tasks, simulated_state.stations)

            if not robot.actions:
                processed.add(robot.id)
                continue

            action = random.choice(robot.actions)
            robot.execute(action)

            for r in simulated_state.robots:
                if r.is_busy():
                    r.move_towards_task()
                    if r.has_completed_task():
                        r.finish_task()
                    r.update_battery()

            for task in simulated_state.tasks:
                if problem.is_task_assigned(task) and not task.is_completed():
                    success = task.completition_function(task.assigned_robot, task)
                    task.update_state(success)

            simulated_state.time += simulated_state.time_step

        return self.calcular_recompensa(simulated_state, self.tree, problem)
