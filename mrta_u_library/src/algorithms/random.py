import logging
import random
from ..core.interfaces import Simulation
from ..core.state import State
from ..core.robot import Robot
from ..core.task import Task
from mrta_u_library.src.core.world import World

class Simulation_Random(Simulation):
    def sim(self, state: State, world: World):
        logging.info("Iniciando simulacion Random.")
        logging.debug(f"Estado inicial Random: Budget: {state.budget} | Time: {state.time}")

        while not state.is_finished():
            logging.debug(f"Presupuesto actual: {state.budget} | Tiempo actual: {state.time}")

            for robot in state.robots:
                # Actualiza acciones disponibles
                robot.update_actions(state, state.tasks, world.stations)
                logging.debug(f"Robot {robot.id} - Acciones disponibles: {robot.actions}")

                if robot.actions:
                    action = random.choice(robot.actions)
                    robot.execute(state, action)
                    logging.info(f"Robot {robot.id} ejecuta accion aleatoria: {action}")
                else:
                    logging.warning(f"Robot {robot.id} no tiene acciones disponibles.")

            # Actualizar tareas expiradas
            for task in state.tasks:
                if task.time_deadline < state.time and task.state not in ["completed", "expired"]:
                    logging.debug(f"La tarea {task.id} con deadline {task.time_deadline} caduco en {state.time}")
                    task.state = "expired"

            # Avanzar estado
            state.time += world.time_step
            state.budget -= world.time_step
            state.id += 1
            logging.info(f"Estado actualizado Random: {state.log_print()}")

        logging.info(f"Fin de simulacion Random: {state.finalizado()}")
