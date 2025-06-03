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

class Simulation_ISMCTS(Simulation):
    def sim(self, state: State, world: World, first: bool = True):
        logging.info("Iniciando simulacion ISMCTS.")
        logging.debug(f"Estado de la simulacion ISMCTS: Budget: {state.budget} | Time: {state.time}")
    
        while not state.is_finished():  # Mientras que ele stado no sea final
            logging.debug(f"Presupuesto actual: {state.budget} | Tiempo: {state.time}")
            
            self.run(world, state.budget, state, first) # Hacemos la llamada al simulador 
            if first:
                first = False   #Una vez se hace la primera llamada ya se pone first a False 

            # Fase de ejecución
            for robot in state.robots:  # Para cada robot 
                
                robot.update_actions(world, state.tasks, world.stations) # Actualizamos sus nuevas acciones disponibles
                logging.debug(f"Robot {robot.id} acciones actualizadas: {robot.actions}")
                selected_action= self.tree[robot.id].best_child(robot.actions)  # Cogemos la accion del arbol del robot, si no existe le ponemos None
                
                #selected_action = self.tree[robot.id].action            # Cogemos como accion aquella que tiene en el nodo
                if robot.state == 'available' and robot.task is None:   # Si esta disponible y no tiene una tarea asignada
                    logging.debug(f"Robot {robot.id} disponible y sin tarea asignada.")
                    logging.debug(f"Tree Node Robot {self.tree[robot.id].logger_print()} ")

                    
                    if selected_action is not None:                     # Si la accion seleccionada no es None
                        robot.task = selected_action[1]                 # Se la ponemos como tarea 
                        logging.debug(f"Robot {robot.id} recibe tarea {robot.task.id}")
                    else:
                        logging.debug(f"Robot {robot.id} no tiene ninguna accion seleccionada.")

            
                if selected_action != None:         # Si la accion no era None
                    robot.execute(state,selected_action)  # La ejecuta
                    if robot.is_busy():             # Si esta ocupado
                        task = robot.task           # Decimos que la tarea es la del robot
                        
                        success = task.completion_function()    # Vemos si se completo la tarea
                        task.update_state(success)              # Actualizamos el estado dependiendo del resultado

                        if success:
                            logging.debug(f"Robot {robot.id} completo la tarea {task.id}")
                        else:
                            logging.debug(f"Robot {robot.id} no pudo completar la tarea {task.id}")

                        robot.finish_task(state)         # Le decimos al robot que finalice la taea
                        logging.debug(f"Robot {robot.id} - bateria actual: {robot.battery:.2f}")
                
                # Actualiza árbol
                current_node = self.tree[robot.id]  # Cogemos el nodo actual del arbol del robot
                if selected_action is not None and selected_action not in current_node.children:    # Si la accion no es None y no está en los hijos
                    new_node = TreeNode(                # Creamos un nuevo nodo con esa accion 
                        robot_id=robot.id,
                        parent=current_node,
                        action=selected_action,
                        level=current_node.level + 1
                    )
                    current_node.add_child(selected_action, new_node)   # Lo añadimos al nodo actual
                    self.tree[robot.id] = new_node                      # Acctualizamos el arbol del rbot
                else:   # Si ya estaba en el arbol
                    self.tree[robot.id] = current_node.children.get(selected_action, current_node)  # Actualizamos el arbol con ese nodo 

            for task in state.tasks:    # Por cada tarea
                if task.time_deadline < state.time and task.state!='completed' and task.state!='expired': # Si el tiempo para completarlo es menor al del mundo y no se completo o no expiro ya
                    logging.debug(f"La tarea {task.id} con deadline {task.time_deadline} caduco en el momento {state.time}")
                    task.state='expired'# La marcamos como caducada

            # Avanzar el estado
            state.time += world.time_step
            state.budget -= world.time_step
            state.id += 1
            logging.info(f"Estado actualizado:{state.log_print()}")
        logging.info(f"Final ISMCTS {state.finalizado()}")
        for robot in state.robots:
            logging.info(f"Robot {robot.id} - arbol finalizado: {self.root_nodes[robot.id].logger_print_full_tree()}")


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


        reward=self.ejecutar_tree_search(state, self.tree, problem, budget)  # Hacemos el tree search con los arboles y calculamos recompensa

        for robot in state.robots:                  # Para cada robot
            self.update_tree_backup(robot, reward)  # Le actualizamos la recompensa

        for robot in state.robots:                  # Para cada robot
            self.tree[robot.id].action = self.tree[robot.id].get_best_action()  # Ponemos como accion la mejor accion del nodo

    def ejecutar_tree_search(self, state: State, tree: Dict[int, TreeNode], problem: World, budget: float):
        logging.info("Ejecutando busqueda en arbol.")
        explorados = []         # Creamos una lista de explorados
        taken_tasks = set()     # Y un conjunto de las tareas que ya han cogido los otros robots
        
        while not state.is_finished() and len(explorados) < problem.num_robots:     # Si el estado no es final y aun no hemos explorados todos los robots
            robots = [r for r in state.robots if r.id not in explorados]            # Cogemos la lista de robots sin explorar
            robot = min(robots, key=lambda r: r.next_time_available())              # El robot seleccionado sera el primero en estar disponible
            current_node = tree[robot.id]                                           # Cogemos el nodo del arbol del robot

            logging.debug(f"Explorando arbol del robot {robot.id} en nivel {current_node.level}")
            explorados.append(robot.id)                                             # Añadimos el robot a los explorados
            logging.debug(f"Nodo actual: {current_node.logger_print()}")

            selected_node = self.tree_policy(robot, current_node, state, problem, taken_tasks)  # Aplicamos el tree_policy al nodo seleccionado
            reward=self.default_policy(selected_node, state, problem)                      # Hacemos el default policy
        return reward

    def tree_policy(self, robot: Robot, current_node: TreeNode, state: State, problem: World, taken_tasks: set) -> TreeNode:
        """
        Aplica la política de árbol IS-MCTS: selección y expansión.
        """
        while not state.is_finished():  # Si el estado no es final
            robot.update_actions(problem, state.tasks, problem.stations)    # Actualizamos las acciones del robot
            valid_actions = [a for a in robot.actions if a is not None and a[1].id not in taken_tasks ] # Las acciones validas seran aquellas no escogidas por otras anteriormente de las disponibles del robot

            if current_node.is_leaf():      # Si el nodo es hoja
                if valid_actions:           # Y tiene acciones validas
                    best_action = current_node.best_child(valid_actions)    # Cogemos la mejor accion
                    if best_action is not None:                             # Si no es None
                        new_node = TreeNode(                                # Creamos un nuevo nodo
                            robot_id=robot.id,
                            parent=current_node,
                            action=best_action,
                            level=current_node.level + 1
                        )
                        current_node.add_child(best_action, new_node)       # Le añadimos el hijo al nodo actual
                        taken_tasks.add(best_action[1].id)                  # Añadimos la accion seleccionada a la lista
                        return new_node                                     # Devolvemos el nuevo nodo
                    else:                   # Si su mejor accion es None
                        return current_node # Devolvemos el nodo actual
                else:                       # Si notiene acciones validas
                    return current_node     # Devolvemos el nodo actual
            else:                                                   # Si no era un nodo hpja continuamos bajando por el árbol
                selected = current_node.best_child(robot.actions)   # Escogemos el mejor hijo del nodo
                if selected not in current_node.children:           # Si el nodo seleccionado no esta entre los hijos del actual
                    new_node = TreeNode(                            # Creamos un nuevo nodo
                        robot_id=robot.id,
                        parent=current_node,
                        action=selected,
                        level=current_node.level + 1
                    )
                    current_node.add_child(selected, new_node)      # Lo añadimos al actual
                    taken_tasks.add(selected[1].id)                 # Añadimos la tarea seleccionada
                    return new_node                                 # Devolvemos el nuevo nodo
                current_node = current_node.children[selected]      # Si estaba entre los hijos actualizamos el nodo actual a ese

        return current_node                                         # Devolvemos el nodo actual

    # Idea suma ponderada entre dos factores hiperparametros (num robots no exhaustos (K1=0,6) y las tareas realizadas (K2=0,4))
    def calcular_recompensa(self, state: State, k1: float=1, k2 : float =0.0 ) -> float:
        completed_tasks = sum(1 for t in state.tasks if t.state == 'completed') # Numero de tareas completadas en el estado
        finished_robots = sum(1 for t in state.robots if t.state == 'finished')      # Numero de robots finalizados 
        tasks= completed_tasks / len(state.tasks)       # Tareas completadas entre las totales 
        robots= finished_robots / len(state.robots)     # Robots finalizados entre los totales
        return k1 * tasks + k2 * robots

    def update_tree_backup(self, robot: Robot, reward: float):
        node = self.tree[robot.id]          # Escogemo el arbol del robot
        for n in node.path_from_root():     # Vamos escogiendo los nodos hasta la raiz
            n.update(reward)                # Actualizamos los valores con la recompensa 
        logging.info(f"Actualizado arbol del robot {robot.id} con recompensa {reward}")

    def default_policy(self, node: TreeNode, state: State, problem: World) -> float:
        simulated_state = state.clone() # El estado simulado se clona para aplicar la politica por defecto
        processed = set()   # Conjunto de robots ya procesados 
        logging.info(f"Ejecutando default_policy desde el nodo {node}")
        logging.debug(f"Estado simulado inicial: {simulated_state.log_print()}")
        while (not simulated_state.is_finished()) and len(processed) < len(simulated_state.robots): # Mientras que el estado simulado no sea final 
            robots = [r for r in simulated_state.robots if r.id not in processed] # Cogemos los robots no procesados
            if not robots:  # Si no quedan robots
                break       # Acabamos
            robot = min(robots, key=lambda r: r.next_time_available())  # De los no procesados cogemos el primero disponible
            logging.debug(f"[Simulacion] Robot {robot.id} en tiempo {simulated_state.time}, estado: {robot.state}, bateria: {robot.battery:.2f}")

            if robot.state == 'available' and robot.task is None and robot.battery>0:   # Si esta disponible, sin tarea y con bateria
                robot.task = problem.assignment_policy(robot, simulated_state.tasks)    # Le asignamos una tarea con el assigment policy del problema
                logging.debug(f"[Simulacion] Robot {robot.id} asignado a tarea {robot.task.id if robot.task else 'None'}")

            #tareas_to_do = [task for task in simulated_state.tasks if task.state not in ("completed", "expired")]
            #logging.debug(f"[Simulacion] Robot {robot.id} actualiza acciones estando {robot.state}. Tareas to do: {len(tareas_to_do)} Estado tareas: {[task.state for task in simulated_state.tasks]}")
            robot.update_actions(simulated_state, simulated_state.tasks, problem.stations)  # Actualizamos sus acciones disponibles
            logging.debug(f"[Simulacion] Acciones posibles del robot {robot.id}: {(robot.actions)}")

            if not robot.actions:   # Si no tiene acciones
                logging.debug(f"[Simulacion] Robot {robot.id} sin acciones disponibles. Se marca como procesado.")
                processed.add(robot.id) # Lo marcamos como procesado
                continue                # Seguimos con el siguiente robot

            action = robot.actions[0]   # Si tiene acciones cogemos la primera 
            if action is not None and robot.battery >0: # Si no es None y tiene bateria
                logging.debug(f"[Simulacion] Robot {robot.id} ejecuta accion: {action[0], action[1].id}")
                robot.execute(simulated_state,action)   # La ejecutamos
            else:                       # Si no tiene acciones o no le queda bateria
                logging.debug(f"[Simulacion] Robot {robot.id} no tiene acciones disponibles o esta exausto. Se marca como procesado.")
                processed.add(robot.id) # Lo marcamos como procesado
                continue                # Continuamos con el siguiente robot

            for task in simulated_state.tasks:  # Para cada tarea del estado
                if problem.is_task_assigned(task) and not task.state == 'completed':    # Si esta asignada y no completada
                    success = task.completion_function()    # Vemos si se completo
                    task.update_state(success)              # Actualizamos su estado
                    logging.debug(f"[Simulacion] Tarea {task.id} evaluada. Completada?: {task.state}")
                    robot.finish_task(simulated_state)                     # Le decimos al robot que termine su ejecucion

            simulated_state.time += simulated_state.step    # Avanzamos en uno el tiempo de la simulacion
            simulated_state.budget -= simulated_state.step  # Decrementamos el budget
            logging.debug(f"[Simulacion] Avanzando tiempo simulado a {simulated_state.time}")

        reward = self.calcular_recompensa(simulated_state, problem.k1, problem.k2)  # Calculamos la recompensa
        logging.debug(f"[Simulacion] Recompensa calculada para default_policy: {reward}")
        return reward   # Devolvemos la recompensa
