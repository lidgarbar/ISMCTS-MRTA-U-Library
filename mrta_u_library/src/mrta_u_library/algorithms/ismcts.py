# encoding: utf-8
import numpy as np
import logging
import math
import random
from typing import *
import copy 
from ..core.interfaces import SimulationInterface
from ..core.state import State
from ..core.world import World
from ..core.node import Node

class Simulation_ISMCTS(SimulationInterface):
    def sim(self, state: State, world: World, first: bool = True):
        """
        Simulates the ISMCTS starting with an initial state and world.

        :param state: Current simulation State object containing tasks and robots.
        :param world: World object with environment configuration (stations, time_step, budget, etc).
        :param first: Boolean used for the creation of the tree search for every agent in the simulation.
        :return: None
        """  
        logging.info("ISMCTS MAIN: Starting simulation ISMCTS.")
        logging.debug(f"ISMCTS MAIN: State ISMCTS simulation: Budget: {state.budget} | Time: {state.time}")

        while not state.is_finished():  # Mientras que el estado no sea final
            logging.debug(f"ISMCTS MAIN: Current Budget: {state.budget} | Tiempo: {state.time}")
            
            self.run(world, world.budget, state, first) # Hacemos la llamada al simulador 
            if first:
                first = False   # Una vez se hace la primera llamada ya se pone first a False 

            for task in state.tasks:            # Por cada tarea
                if task.time_assigned is None:  # Si no está asignada
                    task.update(state)          # Actualizamos el estado de la tarea , si ha caducado

            # Fase de ejecución
            for robot in state.robots:              # Para cada robot 
                robot.update_availability(state)    # Actualizamos su disponibilidad, revisamos si está available y hacemos ejecucion de tareas
                
                

                if robot.state == 'available':                                      # Si el robot pasa a estar available 
                    robot.update_actions(state, state.tasks, world.stations)        # Actualizamos las tareas que puede realizar ahora  
                    logging.debug(f"ISMCTS MAIN: Robot {robot.id} acciones actualizadas: {[(str(a[0]), str(getattr(a[1],'id',a[1]))) for a in robot.actions]}")
                    selected_action = self.tree[robot.id].best_child(robot.actions) # Cogemos el mejor hijo entre las acciones que puede ejecutar y están en el arbol del robot

                    if selected_action is not None:                                 # Si tiene una acción seleccionada
                        outcome, state = robot.execute(state, selected_action)      # Calculamos el outcome de aplicar dicha accion 
                        if selected_action[0] == "take_task":                       # Si era realizar una tarea actualizaremos a continuacion el estado de la tarea
                            task_id = selected_action[1].id                         
                            task_in_state = next(t for t in state.tasks if t.id == task_id)
                            task_in_state.time_assigned = state.time                # Actualizamos el tiempo de asignacion en el estado como el actual
                            task_in_state.state = "assigned"                        # Decimos que su estado es asignada
                            robot.task = task_in_state                              # Y le ponemos como tarea del robot la tarea seleccionada
                            logging.debug(f"ISMCTS MAIN: Robot {robot.id} take task {robot.task.id}")
                        else:
                            logging.debug(f"ISMCTS MAIN: Robot {robot.id} executed action {selected_action[0]} outcome={outcome}")
                    else:
                        logging.debug(f"ISMCTS MAIN: Robot {robot.id} without selected action.")


            # Avanzamos el tiempo del estado con un paso de simulacion
            state.time += world.time_step   
            state.budget -= world.time_step
            state.id += 1
            logging.info(f"State updated ISMCTS:{state.log_print()}")
        logging.info(f"ISMCTS MAIN: Final ISMCTS {state.finalizado()}")
        for robot in state.robots:
            logging.debug(f"ISMCTS MAIN: Robot {robot.id} - finish tree: {self.tree[robot.id].logger_print_full_tree()}")


    def run(self, world: World, budget: float, state: State, first: bool = True) -> State:
        """
        Executes the ISMCTS algorithm at each step, updating the trees and computing the best actions possible.

        :param world: World object with environment configuration (stations, time_step, budget, etc).
        :param budget: Float indicating the number of steps allowed to run the algorithm.
        :param state: Current State object to run ISMCTS on.
        :param first: Boolean used for creating the tree search for every agent in the first iteration.
        :return: The updated State object after running ISMCTS.
        """ 
        logging.debug("ISMCTS RUN: Executing tree search for all the robots.")
        if first:                   # Si está fue la primera llamada
            self.tree = {}          # Inicializamos los arboles
            self.root_nodes = {}    # E inicializamos los nodos root
            logging.debug("ISMCTS RUN: Starting tree search for all the robots.")
            for robot in state.robots:                                              # Para cada robot                                                      
                root = Node(robot_id=robot.id, parent=None, action=None, level=0)   # Creamos un nodo root
                self.tree[robot.id] = root                                          # E inicializamos el arbol con ese nodo
                self.root_nodes[robot.id] = root                                    # Y tambien lo inicializamos en los nodos root

        while budget > 0:                                                                               # Mientras que el budget no se haya terminado seguimos planificacndo
            copy_state = copy.deepcopy(state)   # <-- copia por cada simulación                        # Hacemos una copia del estado por cada simulacion
            V_actualizados, estado_terminal = self.tree_policy(copy_state, self.tree, world, budget)  # Ejecutamos el tree_policy para cada arbol
            recompensa = self.default_policy(world, estado_terminal)                                  # Ejecutamos el default policy con el estado y devolvemos la recompensa 
            logging.debug(f"ISMCTS RUN: Reward {recompensa}")

            for robot_id, leaf_node in V_actualizados.items():
                root_node = self.root_nodes.get(robot_id)
                if root_node is None:
                    logging.error(f"ISMCTS RUN: there is no root for robot {robot_id}")
                    continue
                logging.debug(f"ISMCTS RUN: Updated tree for robot {robot_id} - leaf: {leaf_node}")
                self.backup(leaf_node, root_node, recompensa)

            budget -= 1

    def _advance_to_next_event(self, state):
        """
        Advances the simulation time to the next available event across all robots.
        Updates robot availability and task deadlines accordingly.

        :param state: Current State object to update to the next event.
        :return: None
        """
        future_times = []
        for r in state.robots:
            na = getattr(r, "next_available", None)
            # considerar solamente valores numéricos finitos mayores que time
            if na is None:
                continue
            try:
                if na > state.time and math.isfinite(na):
                    future_times.append(na)
            except TypeError:
                continue

        if not future_times:
            return  # nada que avanzar

        next_t = min(future_times)
        state.time = next_t
        # actualizar disponibilidad de TODOS los robots en el nuevo tiempo
        for r in state.robots:
            r.update_availability(state)
        # actualizar tareas por deadline
        for t in state.tasks:
            if t.time_assigned is None:
                t.update(state)

    def tree_policy(self, state, tree, world, budget, k=1 / math.sqrt(2), max_children=None):
        """
        ISMCTS tree policy: selects and expands nodes following UCT until a leaf is reached.

        :param state: Current State object to simulate.
        :param tree: Dictionary mapping robot IDs to their root nodes.
        :param world: World object with environment configuration.
        :param budget: Current simulation budget.
        :param k: Exploration parameter for UCT.
        :param max_children: Optional limit on number of children nodes to expand.
        :return: Tuple (V, state) where V is a dictionary of updated leaf nodes and state is the terminal State reached.
        """
        S = set()                           # robots procesados
        n = len(state.robots)
        V = {i: tree[i] for i in range(n)}
        logging.debug("ISMCTS TREE_POLICY: Starting tree policy")

        while not state.is_finished() and len(S) < n:
            i = min((j for j in range(n) if j not in S),
                    key=lambda j: state.robots[j].next_time_available())

            robot = state.robots[i]
            vi = V[i]
            logging.debug(f"ISMCTS TREE_POLICY: selected robot {i} | vi level={getattr(vi,'level',None)}")

            # actualizar estado y acciones iniciales
            robot.update_availability(state)
            robot.update_actions(state, state.tasks, state.stations)
            available_actions = robot.actions

            # si no hay acciones desde el inicio, marcar y seguir con el siguiente robot
            if not available_actions:
                S.add(i)
                logging.debug(f"ISMCTS TREE_POLICY: robot {i} without actions -> getting added to S")
                continue

            # Bucle interno: repetimos hasta que no queden acciones, best_child devuelva None, o termine el estado
            while not state.is_finished():
                unexplored_actions = vi.get_unexplored_actions(state, available_actions)
                logging.debug(f"ISMCTS TREE_POLICY: robot {i} unexplored_actions={[ (a[0], getattr(a[1],'id',a[1])) for a in unexplored_actions ]}")

                if unexplored_actions:
                    # expansión: tomar una acción no-explorada al azar
                    a = random.choice(unexplored_actions)
                    new_action_node = Node(
                        robot_id=i,
                        parent=vi,
                        action=a,
                        node_type="action",
                        level=vi.level + 1
                    )
                    vi.add_child(a, new_action_node)
                    logging.debug(f"ISMCTS TREE_POLICY: robot {i} expand action {a} under vi.level={vi.level}")

                    # simular acción y avanzar tiempo
                    outcome, state = robot.execute(state, a)
                    logging.debug(f"ISMCTS TREE_POLICY: robot {i} simulate action {a} -> outcome={outcome}")
                    self._advance_to_next_event(state)

                    # crear chance node y añadir hijos acción disponibles tras el outcome
                    chance_node = Node(
                        robot_id=i,
                        parent=new_action_node,
                        outcome=outcome,
                        node_type="chance",
                        level=new_action_node.level + 1
                    )
                    new_action_node.add_child(outcome, chance_node)

                    robot = state.robots[i]
                    robot.update_availability(state)
                    robot.update_actions(state, state.tasks, state.stations)
                    next_actions = robot.actions

                    if max_children is None:
                        to_add = next_actions.copy()
                    else:
                        to_add = next_actions[:max_children]

                    for na in to_add:
                        if chance_node.get_child_with_action(na) is not None:
                            continue
                        child_action_node = Node(
                            robot_id=i,
                            parent=chance_node,
                            action=na,
                            node_type="action",
                            level=chance_node.level + 1
                        )
                        chance_node.add_child(na, child_action_node)
                        logging.debug(f"ISMCTS TREE_POLICY: created child action {na} under chance (robot {i})")

                    vi = chance_node

                else:
                    # selección UCT cuando no hay acciones no-exploradas
                    selected_action = vi.best_child(available_actions, exploration_param=k)
                    logging.debug(f"ISMCTS TREE_POLICY: robot {i} best_child selected = {selected_action}")

                    if selected_action is None:
                        logging.debug(f"ISMCTS TREE_POLICY: robot {i} best_child is None -> end secuence")
                        break  # salir del bucle interno

                    # actualizar available_count (equivalente a incrementar n'(c) para los hijos relevantes)
                    for cnode in vi.get_children_for_state(state):
                        cnode.available_count = getattr(cnode, "available_count", 0) + 1

                    selected_child = vi.get_child_with_action(selected_action)
                    if selected_child is None:
                        selected_child = Node(robot_id=i, parent=vi, action=selected_action, node_type="action", level=vi.level + 1)
                        vi.add_child(selected_action, selected_child)

                    outcome, state = robot.execute(state, selected_action)
                    logging.debug(f"ISMCTS TREE_POLICY: robot {i} simulate selected_action {selected_action} -> outcome={outcome}")
                    self._advance_to_next_event(state)

                    if not selected_child.has_child_with_outcome(outcome):
                        new_chance = Node(robot_id=i, parent=selected_child, outcome=outcome, node_type="chance", level=selected_child.level + 1)
                        selected_child.add_child(outcome, new_chance)

                    chance_node = selected_child.get_child_with_outcome(outcome)

                    # añadir las próximas acciones como hijos de la chance node
                    robot = state.robots[i]
                    robot.update_availability(state)
                    robot.update_actions(state, state.tasks, state.stations)
                    next_actions = robot.actions

                    if max_children is None:
                        to_add = next_actions.copy()
                    else:
                        to_add = next_actions[:max_children]

                    for na in to_add:
                        if chance_node.get_child_with_action(na) is not None:
                            continue
                        child_action_node = Node(robot_id=i, parent=chance_node, action=na, node_type="action", level=chance_node.level + 1)
                        chance_node.add_child(na, child_action_node)
                        logging.debug(f"ISMCTS TREE_POLICY: created child action {na} under chance (robot {i}) [best_child case]")

                    vi = chance_node

                # recalc acciones para la condición del while
                robot = state.robots[i]
                robot.update_availability(state)
                robot.update_actions(state, state.tasks, state.stations)
                available_actions = robot.actions

                if not available_actions:
                    S.add(i)
                    logging.debug(f"ISMCTS TREE_POLICY: after outcome robot {i} without actions -> added to S and break loop")
                    break

            # aseguramos que, pase lo que pase, el robot queda marcado como procesado UNA sola vez
            S.add(i)

            V[i] = vi
            logging.debug(f"ISMCTS TREE_POLICY: robot {i} end iteration | new vi level={vi.level} | S={S}")

        logging.debug("TREE_POLICY: ended")
        return V, state



    def compute_reward(self, state: State, k1: float = 0.5, k2: float = 0.5) -> float:
        """
        Computes the collaborative reward for a given state.

        :param state: State object containing robots and tasks.
        :param k1: Weight for the task completion ratio.
        :param k2: Weight for the finished robots ratio.
        :return: Float reward value in range [0,1].
        """
        completed_tasks = sum(1 for t in state.tasks if t.state == 'completed')
        finished_robots = sum(1 for r in state.robots if r.state == 'finished')
        tasks_ratio = completed_tasks / len(state.tasks) if len(state.tasks) > 0 else 0.0
        robots_ratio = finished_robots / len(state.robots) if len(state.robots) > 0 else 0.0
        reward = k1 * tasks_ratio + k2 * robots_ratio
        logging.debug(f"ISMCTS REWARD: completed_tasks={completed_tasks} total_tasks={len(state.tasks)} tasks_ratio={tasks_ratio:.3f} finished_robots={finished_robots} total_robots={len(state.robots)} robots_ratio={robots_ratio:.3f} reward={reward:.3f}")
        return reward


    def backup(self, v: Node, v0: Node, r: float):
        """
        Algorithm 5: Backup. 
        Propagates reward r from node v up to node v0 (inclusive), updating visits and values.

        :param v: The leaf Node reached in the simulation.
        :param v0: The root Node to backpropagate to.
        :param r: Float reward to propagate.
        :return: None
        """
        node = v
        logging.debug(f"ISMCTS BACKUP: start backup | initial node: {v.logger_print() if hasattr(v,'logger_print') else v} until root: {v0.logger_print() if hasattr(v0,'logger_print') else v0} | r={r}")
        while node is not None:
            node.visits += 1
            node.value += r
            logging.debug(f"ISMCTS BACKUP: updated node: {node.logger_print() if hasattr(node,'logger_print') else node} | visits={node.visits} value={node.value:.3f}")
            if node is v0:
                logging.debug("ISMCTS BACKUP: reached v0 -> end backup")
                return
            node = node.parent

        # Si llegamos aqui, v0 no era ancestro de v
        raise ValueError("backup: 'v0' not a ancestor of 'v'.")
    
    def default_policy(self, world, s):
        """
        ISMCTS default policy (rollout). Runs a random simulation until a terminal state is reached
        and computes the reward.

        :param world: World object with environment configuration.
        :param s: Starting State object for the rollout.
        :return: Float reward obtained from the rollout.
        """        
        copy_state = copy.deepcopy(s)
        n = len(copy_state.robots)
        S = set()  # 1 S ← ∅

        # Protección contra bucle infinito en casos degenerados
        while not copy_state.is_finished():
            if len(S) >= n:
                logging.debug("ISMCTS DEFAULT_POLICY: all agents in S but state not finish. Breaking loop to avoid infinites loop.")
                break

            # seleccionar entre los agentes no en S por next_time_available
            candidates = [j for j in range(n) if j not in S]
            if not candidates:
                break

            i = min(candidates, key=lambda j: copy_state.robots[j].next_time_available())
            robot = copy_state.robots[i]

            # --- FORZAR actualización de disponibilidad en la copia (crucial)
            robot.update_availability(copy_state)

            # actualizar acciones disponibles en la copia
            robot.update_actions(copy_state, copy_state.tasks, copy_state.stations)
            acciones = robot.actions  # A(s, i)

            logging.debug(
                "ISMCTS DEFAULT_POLICY: Robot %d (id:%s) state=%s next_av=%s acciones_len=%d acciones_preview=%s",
                i, hex(id(robot)), robot.state, getattr(robot, "next_available", None),
                len(acciones),
                [(a[0], getattr(a[1], "id", a[1])) for a in acciones]
            )

            # recheck si no hay acciones (como antes)
            if not acciones:
                robot.update_availability(copy_state)
                robot.update_actions(copy_state, copy_state.tasks, copy_state.stations)
                acciones = robot.actions
                logging.debug(
                    "ISMCTS DEFAULT_POLICY (recheck): Robot %d acciones_len=%d acciones_preview=%s",
                    i, len(acciones), [(a[0], getattr(a[1], "id", a[1])) for a in acciones]
                )

            # 4 if A(s, i) = ∅ then
            if not acciones:
                S.add(i)
                logging.debug(F"ISMCTS DEFAULT_POLICY: Robot {i} without actions. Added to S.")
                continue

            # NUEVO: si la única (o la elegida) acción es 'end' la tratamos como "sin acciones útiles"
            # Evita ejecutar 'end' repetidamente y marca al agente como finalizado en la política por defecto.
            # Si quieres que 'end' se ejecute en la simulación real, eso sigue ocurriendo fuera de default_policy.
            posibles = [a for a in acciones if a[0] != "end"]
            if not posibles:
                # sólo hay 'end' (o todas las acciones son 'end') => no hay acciones útiles
                S.add(i)
                logging.debug(F"ISMCTS DEFAULT_POLICY: Robot {i} only action 'end' => added to S (no execute).")
                continue

            # 7 choose a from A(s, i) uniformly at random (ahora entre acciones útiles)
            a = random.choice(posibles)
            logging.debug(F"ISMCTS DEFAULT_POLICY: Robot {i} random action selected {(a[0], getattr(a[1],'id',a[1]))}.")

            # 8 (_, s) ← Sim(1, a, s)
            _, copy_state = robot.execute(copy_state, a)
            # avanzar tiempo en la copia hasta el siguiente evento y actualizar disponibilidad
            self._advance_to_next_event(copy_state)

        # 9 return Reward(s)
        try:
            return self.compute_reward(copy_state)
        except TypeError:
            try:
                last_agent = None if len(S) == 0 else max(S)
                return self.compute_reward(copy_state, last_agent)
            except Exception:
                raise

