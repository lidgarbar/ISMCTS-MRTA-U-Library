# encoding: utf-8
import numpy as np
import logging
import random
from typing import Dict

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

class Simulation(Simulation):
    def sim(self, state: State, world: World, first: bool = True):
        logging.info("Iniciando simulacion.")
        logging.debug(f"Estado de la simulacion: Budget: {state.budget} | Time: {state.time}")

        while not state.is_finished():
            logging.debug(f"Presupuesto actual: {state.budget} | Tiempo: {state.time}")
            
            self.run(world, state.budget, state, first)
            if first:
                first = False

            for robot in state.robots:
                if robot.state == 'available' and robot.task is None:
                    logging.debug(f"Robot {robot.id} disponible y sin tarea asignada.")
                    logging.debug(f"Tree Node Robot {self.tree[robot.id].logger_print()} ")
                    robot.task = self.tree[robot.id].action[1]
                    robot.state = 'busy'
                    logging.debug(f"Robot {robot.id} recibe tarea {robot.task.id if robot.task else 'None'}")

                robot.update_actions(world, state.tasks, world.stations)
                executed_action = robot.actions[0] if robot.actions else None
                robot.execute(executed_action)

                # Actualiza árbol
                current_node = self.tree[robot.id]

                if executed_action is not None and executed_action not in current_node.children:
                    new_node = TreeNode(
                        robot_id=robot.id,
                        parent=current_node,
                        action=executed_action,
                        level=current_node.level + 1
                    )
                    current_node.add_child(executed_action, new_node)
                    self.tree[robot.id] = new_node
                else:
                    self.tree[robot.id] = current_node.children.get(executed_action, current_node)


            for robot in state.robots:
                if robot.is_busy():
                    for task in state.tasks:
                        if world.is_task_assigned(task) and task.state != 'completed':
                            success = task.completion_function()
                            task.update_state(success)  

                            if success:
                                logging.debug(f"Robot {robot.id} completo la tarea {task.id}")
                            else:
                                logging.debug(f"Robot {robot.id} no pudo completar la tarea {task.id}")
                            robot.task = task
                        
                    robot.finish_task()
                    logging.debug(f"Robot {robot.id} - bateria actual: {robot.battery:.2f}")

            # Al final del bucle
            state.time   += world.time_step
            state.budget -= world.time_step
            state.id += 1
            logging.info(f"Estado actualizado:{state.log_print()}")
            
            


    def run(self, problem: World, budget: float, state: State, first: bool = True) -> State:
        logging.info("Ejecutando arbol de busqueda para cada robot.")
        if first:
            self.tree: Dict[int, TreeNode] = {}
            self.root_nodes = {}
            logging.debug("Inicializando arboles de busqueda para cada robot.")

            for robot in state.robots:
                root = TreeNode(robot_id=robot.id, parent=None, action=None, level=0)
                self.tree[robot.id] = root
                self.root_nodes[robot.id] = root

        self.ejecutar_tree_search(state, self.tree, problem, budget)
        reward = self.calcular_recompensa(state)
        for robot in state.robots:
            self.update_tree_backup(robot, reward)
        
        for robot in state.robots: 
            self.tree[robot.id].action = self.tree[robot.id].get_best_action()
       

    def ejecutar_tree_search(self, state: State, tree: Dict[int, TreeNode], problem: World, budget: float):
        logging.info("Ejecutando busqueda en arbol.")
        explorados = []

        while not state.is_finished() and len(explorados) < problem.num_robots:
            robots = [r for r in state.robots if r.id not in explorados]
            robot = min(robots, key=lambda r: r.next_time_available())

            current_node = tree[robot.id]
            logging.debug(f"Explorando arbol del robot {robot.id} en nivel {current_node.level}")
            
            explorados.append(robot.id)
            logging.debug(f"Nodo actual: {current_node.logger_print()}")
            if current_node.is_leaf():
                robot.update_actions(problem, state.tasks, problem.stations)
                logging.debug(f"Robot {robot.id} estado {robot.state} con tareas {[task.state for task in state.tasks]} action: {robot.actions}")
                if robot.actions:
                    #Selecciona la mejor accion en base al Upper Confidence Bound (UCB)
                    best_action = current_node.best_child(robot.actions)

                    if best_action is None:
                        logging.debug(f"Robot {robot.id} sin acciones disponibles. Se marca como procesado.")
                        explorados.append(robot.id)
                        continue
                    logging.debug(f"Mejor accion para el robot {robot.id}: {best_action}")
                    new_node = TreeNode(robot_id=robot.id, parent=current_node, action=best_action, level=current_node.level + 1)
                    current_node.add_child(best_action, new_node)
                    logging.debug(f"Expandido nodo hoja del robot {robot.id} con accion {best_action[0], best_action[1].id}")
            else:   
                selected = current_node.best_child(robot.actions)
                logging.debug(f"Ejecutando politica por defecto desde nodo nivel {current_node.level+1}")
                self.default_policy(selected, state, problem)
                
    def calcular_recompensa(self, state: State) -> float:
        completed_tasks = sum(1 for t in state.tasks if t.state == 'completed')
        return completed_tasks / len(state.tasks) if state.tasks else 0.0

    def update_tree_backup(self, robot: Robot, reward: float):
        node = self.tree[robot.id]
        for n in node.path_from_root():
            n.update(reward)
        logging.info(f"Actualizado arbol del robot {robot.id} con recompensa {reward}")

    def default_policy(self, node: TreeNode, state: State, problem: World) -> float:
        simulated_state = state.clone()
        processed = set()
        logging.info(f"Ejecutando default_policy desde el nodo {node}")
        logging.debug(f"Estado simulado inicial: {simulated_state.log_print()}")
        while (not simulated_state.is_finished()) and len(processed) < len(simulated_state.robots):
            robots = [r for r in simulated_state.robots if r.id not in processed]
            if not robots:
                break
            robot = min(robots, key=lambda r: r.next_time_available())
            logging.debug(f"[Simulacion] Robot {robot.id} en tiempo {simulated_state.time}, estado: {robot.state}, bateria: {robot.battery:.2f}")

            if robot.state == 'available' and robot.task is None:
                robot.task = problem.assignment_policy(robot, simulated_state.tasks)
                logging.debug(f"[Simulacion] Robot {robot.id} asignado a tarea {robot.task.id if robot.task else 'None'}")

            #logging.debug(f"[Simulacion] Robot {robot.id} actualiza acciones estando {robot.state}. Estado tareas: {[task.state for task in simulated_state.tasks]}")
            robot.update_actions(problem, simulated_state.tasks, problem.stations)
            logging.debug(f"[Simulacion] Acciones posibles del robot {robot.id}: {len(robot.actions)}")

            if not robot.actions:
                logging.debug(f"[Simulacion] Robot {robot.id} sin acciones disponibles. Se marca como procesado.")
                processed.add(robot.id)
                continue

            action = robot.actions[0]
            if action is not None:
                logging.debug(f"[Simulacion] Robot {robot.id} ejecuta accion: {action[0], action[1].id}")
                robot.execute(action)
            else:
                logging.debug(f"[Simulacion] Robot {robot.id} no tiene acciones disponibles. Se marca como procesado.")
                processed.add(robot.id)
                continue

            for task in simulated_state.tasks:
                if problem.is_task_assigned(task) and not task.state == 'completed':
                    success = task.completion_function()
                    task.update_state(success)
                    logging.debug(f"[Simulacion] Tarea {task.id} evaluada. Completada?: {task.state}")
                    robot.finish_task()

            simulated_state.time += simulated_state.step
            logging.debug(f"[Simulacion] Avanzando tiempo simulado a {simulated_state.time}")

        reward = self.calcular_recompensa(simulated_state)
        logging.debug(f"[Simulacion] Recompensa calculada para default_policy: {reward}")
        return reward
