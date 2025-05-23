# encoding: utf-8
import numpy as np
import logging
import random
from typing import Dict, Tuple, Any, List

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
        while not state.is_finished():
            logging.debug(f"Presupuesto actual: {state.budget} | Tiempo: {state.time}")
            self.run(world, state.budget, state, first)
            if first:
                first = False

            # Fase de ejecución real
            for robot in state.robots:
                root = self.root_nodes[robot.id]
                action = root.action
                if robot.state == 'available' and robot.task is None and action is not None:
                    robot.task = action[1]
                    logging.debug(f"Robot {robot.id} recibe tarea {robot.task.id}")
                robot.update_actions(world, state.tasks, world.stations)
                if action is not None:
                    robot.execute(state, action)
                    if robot.is_busy():
                        t = robot.task
                        success = t.completion_function()
                        t.update_state(success)
                        logging.debug(
                            f"Robot {robot.id} "
                            f"{'completó' if success else 'no pudo completar'} tarea {t.id}"
                        )
                        robot.finish_task(state)

            # Caducidad de deadlines
            for t in state.tasks:
                if t.state not in ('completed', 'expired') and t.time_deadline < state.time:
                    t.state = 'expired'
                    logging.debug(f"Tarea {t.id} expiró en t={state.time}")

            state.time   += world.time_step
            state.budget -= world.time_step
            state.id     += 1
            logging.info(f"Estado actualizado: {state.log_print()}")

        logging.info(f"Simulación finalizada: causa={state.finalizado()}")
        # Mostrar árbol final de cada robot
        for rid, root in self.root_nodes.items():
            logging.info(f"Árbol robot {rid}:\n{root.logger_print_full_tree()}")

    def run(self, problem: World, budget: float, state: State, first: bool = True):
        logging.info("Ejecutando árbol de búsqueda para cada robot.")
        if first:
            self.root_nodes: Dict[int, TreeNode] = {}
            for r in state.robots:
                root = TreeNode(robot_id=r.id, parent=None, action=None, level=0)
                self.root_nodes[r.id] = root

        # Por cada robot hacemos una iteración de selección/expansión/simulación/respaldo
        for robot in state.robots:
            root = self.root_nodes[robot.id]
            leaf, action, after_state = self.tree_select_and_expand(root, problem, state.clone(), robot.id)
            reward = self.default_policy(leaf, after_state, problem)
            # backup desde leaf hasta raíz
            for n in leaf.path_from_root():
                n.update(reward)

        # Una vez actualizados los valores, fijar las acciones escogidas
        for rid, root in self.root_nodes.items():
            root.action = root.get_best_action()

    def tree_select_and_expand(
        self,
        root: TreeNode,
        problem: World,
        sim_state: State,
        robot_id: int
    ) -> Tuple[TreeNode, Tuple[str, Any], State]:
        node = root
        state_copy = sim_state

        # 1) SELECCIÓN
        while not node.is_leaf():
            valid = self.get_valid_actions(state_copy, problem, robot_id)

            # purgar hijos inválidos
            for a in list(node.children):
                if a not in valid:
                    del node.children[a]

            # elegir mejor con UCB
            action = node.best_child(valid)
            if action not in node.children:
                # acción válida pero aún no expandida → salimos a Expansión
                break

            # descender
            node = node.children[action]
            self.apply_action(state_copy, robot_id, action)

        # 2) EXPANSIÓN
        valid = self.get_valid_actions(state_copy, problem, robot_id)
        unexplored = [a for a in valid if a not in node.children]
        if unexplored:
            action = random.choice(unexplored)
            self.apply_action(state_copy, robot_id, action)
            child = TreeNode(
                robot_id=robot_id,
                parent=node,
                action=action,
                level=node.level + 1
            )
            node.add_child(action, child)
            node = child
        else:
            action = None

        return node, action, state_copy

    def get_valid_actions(self, sim_state: State, problem: World, robot_id: int) -> List[Tuple[str, Any]]:
        robot = next(r for r in sim_state.robots if r.id == robot_id)
        robot.update_actions(sim_state, sim_state.tasks, sim_state.stations)
        valid = []
        for act, obj in robot.actions:
            if act == "take_task":
                if obj.state == "unassigned":
                    valid.append((act, obj))
            else:
                valid.append((act, obj))
        return valid

    def apply_action(self, sim_state: State, robot_id: int, action: Tuple[str, Any]):
        robot = next(r for r in sim_state.robots if r.id == robot_id)
        act, obj = action
        if act == "take_task":
            obj.state = "assigned"
            robot.task = obj
            robot.state = "busy"
        elif act == "complete_task":
            obj.state = "completed"
            robot.task = obj
            robot.finish_task(sim_state)
        else:
            # recharge, wait, end, etc.
            robot.execute(sim_state, action)

    def default_policy(self, node: TreeNode, state: State, problem: World) -> float:
        simulated = state.clone()
        processed = set()
        while not simulated.is_finished() and len(processed) < len(simulated.robots):
            robots = [r for r in simulated.robots if r.id not in processed]
            if not robots:
                break
            rob = min(robots, key=lambda r: r.next_time_available())
            if rob.state == 'available' and rob.task is None and rob.battery > 0:
                rob.task = problem.assignment_policy(rob, simulated.tasks)
            rob.update_actions(simulated, simulated.tasks, simulated.stations)
            if not rob.actions:
                processed.add(rob.id)
                continue
            act = random.choice(rob.actions)
            if act is not None and rob.battery > 0:
                robot.execute(simulated, act)
            else:
                processed.add(rob.id)
                continue
            for t in simulated.tasks:
                if problem.is_task_assigned(t) and t.state != 'completed':
                    success = t.completion_function()
                    t.update_state(success)
                    rob.finish_task(simulated)
            simulated.time   += simulated.step
            simulated.budget -= simulated.step
        # recompensa simple: porcentaje completadas
        done = sum(1 for t in simulated.tasks if t.state == 'completed')
        return done / len(simulated.tasks) if simulated.tasks else 0.0
