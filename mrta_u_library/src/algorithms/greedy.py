# encoding: utf-8
import numpy as np
import logging
from typing import Dict

from ..core.interfaces import Simulation
from ..core.state import State
from ..core.robot import Robot
from ..core.task import Task
from mrta_u_library.src.core.world import World

# Configuración del logger
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler("simulation_greedy.log", mode='w'),
        logging.StreamHandler()
    ]
)

class Simulation_Greedy(Simulation):
    def sim(self, state: State, world: World):
        logging.info("Iniciando simulacion con algoritmo greedy.")
        logging.debug(f"Estado de la simulacion: Budget: {state.budget} | Time: {state.time}")

        while not state.is_finished():
            logging.debug(f"Presupuesto actual: {state.budget} | Tiempo: {state.time}")

            # Asignar tareas greedy
            for robot in state.robots:
                if robot.state == 'available' and robot.task is None:
                    robot.update_actions(world, state.tasks, world.stations)
                    best_action = self.greedy_policy(robot)
                    if best_action:
                        robot.task = best_action[1]
                        logging.debug(f"Robot {robot.id} recibe tarea {robot.task.id} por greedy.")

            # Ejecutar acciones
            for robot in state.robots:
                if robot.task:
                    robot.update_actions(world, state.tasks, world.stations)
                    action = next((a for a in robot.actions if a[1] == robot.task), None)
                    if action:
                        robot.execute(state, action)
                        if robot.is_busy():
                            task = robot.task
                            success = task.completion_function()
                            task.update_state(success)
                            if success:
                                logging.debug(f"Robot {robot.id} completó la tarea {task.id}")
                            else:
                                logging.debug(f"Robot {robot.id} no pudo completar la tarea {task.id}")
                            robot.finish_task(state)
                            logging.debug(f"Robot {robot.id} - batería actual: {robot.battery:.2f}")

            # Expirar tareas caducadas
            for task in state.tasks:
                if task.time_deadline < state.time and task.state != 'completed' and task.state != 'expired':
                    logging.debug(f"La tarea {task.id} con deadline {task.time_deadline} caduco en el momento {state.time}")
                    task.state = 'expired'

            # Avanzar el estado
            state.time += world.time_step
            state.budget -= world.time_step
            state.id += 1
            logging.info(f"Estado actualizado: {state.log_print()}")

        logging.info(f"Causa de finalizacion greedy: {state.finalizado()}")

    def greedy_policy(self, robot: Robot):
        """
        Selecciona la tarea más cercana (en distancia) de entre las disponibles.
        """
        valid_actions = [a for a in robot.actions if a[1].state == 'available']
        # Selección Greedy: elegir la tarea con el time_deadline más cercano (más urgente)
        if valid_actions[0][1] == 'end':
            logging.debug(f"Robot {robot.id}finaliza")
            return valid_actions[0]
        logging.info(f"Acciones disponibles para el robot {robot.id}: {[a for a in valid_actions if a[0] !='end']}")
        
        if not valid_actions:
            return None
        accion= min(valid_actions, key=lambda a: a[1].time_deadline)
        logging.info(f"Accion seleccionada para el robot {robot.id}: {accion.id}")
        return accion

