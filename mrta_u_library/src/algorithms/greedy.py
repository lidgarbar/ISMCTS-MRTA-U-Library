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

            # Fase de ejecución
            for robot in state.robots:  # Para cada robot 
                
                selected_action = self.greedy_policy(robot)            # Cogemos como accion aquella que tiene en el nodo
                logging.info(f"Robot {robot.id} - Accion seleccionada: {selected_action}")
                if robot.state == 'available' and robot.task is None:   # Si esta disponible y no tiene una tarea asignada
                    logging.debug(f"Robot {robot.id} disponible y sin tarea asignada.")
                    
                    
                    if selected_action is not None:                     # Si la accion seleccionada no es None
                        robot.task = selected_action[1]                 # Se la ponemos como tarea 
                        logging.debug(f"Robot {robot.id} recibe tarea {robot.task.id}")
                    else:
                        logging.debug(f"Robot {robot.id} no tiene ninguna accion seleccionada.")

                robot.update_actions(state, state.tasks, world.stations) # Actualizamos sus nuevas acciones disponibles
                logging.debug(f"Robot {robot.id} - Acciones disponibles: {robot.actions}")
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
                
            
            for task in state.tasks:    # Por cada tarea
                if task.time_deadline < state.time and task.state!='completed' and task.state!='expired': # Si el tiempo para completarlo es menor al del mundo y no se completo o no expiro ya
                    logging.debug(f"La tarea {task.id} con deadline {task.time_deadline} caduco en el momento {state.time}")
                    task.state='expired'# La marcamos como caducada

            # Avanzar el estado
            state.time += world.time_step
            state.budget -= world.time_step
            state.id += 1
            logging.info(f"Estado actualizado:{state.log_print()}")
        logging.info(f"Causa de finalizacion Greedy {state.finalizado()}")


    def greedy_policy(self, robot: Robot):
        """
        Selecciona la tarea con la deadline más próxima entre las tareas posibles.
        """
        best_action = None
        min_deadline = float('inf')
        other_action=None
        for action in robot.actions:
            logging.debug(f"Robot {robot.id} - Accion: {action}")
            task = action[1]
            if action[0] != "take_task":
                other_action=action

            if action[0]=="take_task" and task.time_deadline < min_deadline and task.state == 'unassigned':
                min_deadline = task.time_deadline
                best_action = action
        
        
        
        return other_action if best_action is None else best_action

