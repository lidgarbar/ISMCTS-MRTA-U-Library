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

        while not state.is_finished():  # Mientras que ele stado no sea final
            logging.debug(f"Presupuesto actual: {state.budget} | Tiempo: {state.time}")
            
            self.run(world, state.budget, state, first) # Hacemos la llamada al simulador 
            if first:
                first = False   #Una vez se hace la primera llamada ya se pone first a False 

            # Fase de ejecución
            for robot in state.robots:
                selected_action = self.tree[robot.id].action
                if robot.state == 'available' and robot.task is None:
                    logging.debug(f"Robot {robot.id} disponible y sin tarea asignada.")
                    logging.debug(f"Tree Node Robot {self.tree[robot.id].logger_print()} ")

                    
                    if selected_action is not None:
                        robot.task = selected_action[1]
                        logging.debug(f"Robot {robot.id} recibe tarea {robot.task.id}")
                    else:
                        logging.debug(f"Robot {robot.id} no tiene ninguna accion seleccionada.")

                robot.update_actions(world, state.tasks, world.stations)
            
                if selected_action != None:
                    robot.execute(selected_action)
                    if robot.is_busy():
                        # Evaluamos solo la tarea que el robot está ejecutando
                        task = robot.task
                        
                        success = task.completion_function()
                        task.update_state(success)

                        if success:
                            logging.debug(f"Robot {robot.id} completo la tarea {task.id}")
                        else:
                            logging.debug(f"Robot {robot.id} no pudo completar la tarea {task.id}")

                        robot.task = task  # Redundante, pero mantenido por claridad

                        robot.finish_task()
                        logging.debug(f"Robot {robot.id} - bateria actual: {robot.battery:.2f}")
                
                # Actualiza árbol
                current_node = self.tree[robot.id]
                if selected_action is not None and selected_action not in current_node.children:
                    new_node = TreeNode(
                        robot_id=robot.id,
                        parent=current_node,
                        action=selected_action,
                        level=current_node.level + 1
                    )
                    current_node.add_child(selected_action, new_node)
                    self.tree[robot.id] = new_node
                else:
                    self.tree[robot.id] = current_node.children.get(selected_action, current_node)

            

            # Avanzar el estado
            state.time += world.time_step
            state.budget -= world.time_step
            state.id += 1
            logging.info(f"Estado actualizado:{state.log_print()}")



    def run(self, problem: World, budget: float, state: State, first: bool = True) -> State:
        logging.info("Ejecutando arbol de busqueda para cada robot.")
        if first: # Si es la primera llamada
            self.tree: Dict[int, TreeNode] = {} # Inicializamos el arbol como un dic [robor_id, Nodo]
            self.root_nodes = {}   # Los nodos raiz por ahora están vacios 
            logging.debug("Inicializando arboles de busqueda para cada robot.")
            for robot in state.robots:      # Por cada robot
                root = TreeNode(robot_id=robot.id, parent=None, action=None, level=0)   #Creamos un nodo raiz con padre None y accion None
                self.tree[robot.id] = root  # El arbol con la clave del robot actual será el creado 
                self.root_nodes[robot.id] = root # El nodo raíz con la clave del robot actual será el nodo crado 


        self.ejecutar_tree_search(state, self.tree, problem, budget)  # Hacemos el tree search con los arboles 

        reward = self.calcular_recompensa(state)
        for robot in state.robots:
            self.update_tree_backup(robot, reward)

        for robot in state.robots:
            self.tree[robot.id].action = self.tree[robot.id].get_best_action()

    def ejecutar_tree_search(self, state: State, tree: Dict[int, TreeNode], problem: World, budget: float):
        logging.info("Ejecutando busqueda en arbol.")
        explorados = []
        taken_tasks = set()
        
        while not state.is_finished() and len(explorados) < problem.num_robots:
            robots = [r for r in state.robots if r.id not in explorados]
            robot = min(robots, key=lambda r: r.next_time_available())
            current_node = tree[robot.id]

            logging.debug(f"Explorando arbol del robot {robot.id} en nivel {current_node.level}")
            explorados.append(robot.id)
            logging.debug(f"Nodo actual: {current_node.logger_print()}")

            selected_node = self.tree_policy(robot, current_node, state, problem, taken_tasks)
            self.default_policy(selected_node, state, problem)

    def tree_policy(self, robot: Robot, current_node: TreeNode, state: State, problem: World, taken_tasks: set) -> TreeNode:
        """
        Aplica la política de árbol IS-MCTS: selección y expansión.
        """
        while not state.is_finished():
            robot.update_actions(problem, state.tasks, problem.stations)
            valid_actions = [a for a in robot.actions if a[1].id not in taken_tasks]

            if current_node.is_leaf():
                if valid_actions:
                    best_action = current_node.best_child(valid_actions)
                    if best_action is not None:
                        new_node = TreeNode(
                            robot_id=robot.id,
                            parent=current_node,
                            action=best_action,
                            level=current_node.level + 1
                        )
                        current_node.add_child(best_action, new_node)
                        taken_tasks.add(best_action[1].id)
                        return new_node
                    else:
                        return current_node
                else:
                    return current_node
            else:
                # Continuar bajando por el árbol
                selected = current_node.best_child(robot.actions)
                if selected not in current_node.children:
                    new_node = TreeNode(
                        robot_id=robot.id,
                        parent=current_node,
                        action=selected,
                        level=current_node.level + 1
                    )
                    current_node.add_child(selected, new_node)
                    taken_tasks.add(selected[1].id)
                    return new_node
                current_node = current_node.children[selected]

        return current_node

    def calcular_recompensa(self, state: State) -> float:
        completed_tasks = sum(1 for t in state.tasks if t.state == 'completed')
        return completed_tasks / len(state.tasks) if state.tasks else 0.0

    def update_tree_backup(self, robot: Robot, reward: float):
        node = self.tree[robot.id]
        for n in node.path_from_root():
            n.update(reward)
        logging.info(f"Actualizado arbol del robot {robot.id} con recompensa {reward}")

    def default_policy(self, node: TreeNode, state: State, problem: World) -> float:
        simulated_state = state.clone() # El estado simulado se clona para aplicar la politica por defecto
        processed = set()   # Conjunto de robots ya procesados 
        logging.info(f"Ejecutando default_policy desde el nodo {node}")
        logging.debug(f"Estado simulado inicial: {simulated_state.log_print()}")
        while (not simulated_state.is_finished()) and len(processed) < len(simulated_state.robots): # Mientras que el estado simulado no sea final 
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
