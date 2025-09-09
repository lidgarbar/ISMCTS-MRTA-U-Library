import copy
import random
from .task import Task
from typing import List, Tuple, Any
import logging
from .interfaces import RobotInterface

class Robot(RobotInterface):
    """
    Represents a robot in the simulation, including state, battery, tasks, station, and actions.
    """

    def __init__(self, id: int, speed: float, battery: float, position: Tuple[int,int]) -> None:
        """
        Initializes the robot with ID, speed, battery level, and position.

        :param id: Unique identifier of the robot.
        :param speed: Robot's movement speed.
        :param battery: Initial battery level.
        :param position: Robot's position in the grid (x, y).
        """
        self.id = id
        self.speed = speed
        self.state = 'available'
        self.battery = battery
        self.task = None
        self.station = None
        self.position: Tuple[int, int] = position
        self.next_available = 0.0
        self.actions: List[Tuple[str, object]] = []

    def update_availability(self, state):
        """
        Updates robot availability based on current state, completing tasks, recharging, or setting as exhausted.

        :param state: Current simulation state.
        """
        logging.debug(f"UPDATE_AVAILABILITY CALLED: Robot {self.id} state={self.state} next_available={self.next_available} task={getattr(self,'task',None)} time={state.time}")

        if self.next_available is None:         # Si no tiene un tiempo de next_available
            if self.state == 'busy':            # Pero esta ocupado
                logging.warning(f"UPDATE_AVAILABILITY: Robot {self.id} está 'busy' pero next_available is None.")   # Sacamos un warning porque no es normal y volvemos
            return

        if self.next_available > state.time:    # Si el tiempo de disponible es mayor que el tiempo actual
            return                              # Salimos y volvemos porque aun no está disponible

        # --- GESTIÓN DE FIN DE RECARGA ---
        if self.state == 'recharging':          # En otro caso si está recargando
            self.battery = 100                  # Le ponemos la batería a 100
            self.state = 'available'            # Decimos que está disponible
            self.station = None                 # No tiene ninguna estación asignada
            self.next_available = None          # Y ya no tiene un tiempo next_available
            return          

        # --- GESTIÓN NO TAREA ---
        if self.task is None:                   # Sino tiene tarea
            self.state = 'available'            # Está disponible
            self.next_available = None          # Y ya no tiene un tiempo nect_available
            return

        # --- GESTIÓN DE FIN DE TAREA ---
        if hasattr(self.task, "_expected_outcome") and self.task._expected_outcome is not None:     # Ahora bien si tiene tarea y dicha tarea tiene expected_outcome
            success = self.task._expected_outcome                                                   # Decimos que el outcome es el que ya tenía
        else:           
            success = self.task.completion_function()                                               # Pero si no tenía expected, se lo calculamos ahora

        base_cost = self.task.difficulty        # El calculo del consumo tiene como coste base la dificultad
        random_factor = random.uniform(2.5, 6)  # Un factor random
        consumo = base_cost * random_factor     # Y el resultado es el factor random por el base
        self.battery -= consumo                 # Ese será tanto el consumo de la batería del robot
        battery_ok = self.battery >= 0          # Vemos si la batería se agotó

        if not battery_ok:                      # Si se agoto durante la ejecución
            self.battery = 0                    # La ponemos a cero
            success = False                     # Y el outcome de esa tarea será False

        if success:                                         # Si se completó la tarea
            self.task.update_state(True, time=state.time)   # Actualizamos el estado de la tarea con dicho outcome =True
        else:
            self.task.update_state(False)                   # Ahora bien si no se completo actualizamos la tarea con False
            self.task.time_completed = None                 # El tiempo de completado pasa a ser None
            self.task.time_assigned = None                  # Y tambien restauramos el tiempo de asignación a None

        logging.debug(f"UPDATE AVAILABILITY: Robot {self.id}: tarea {self.task.id} finalizada success={success} en t={state.time}")

        # limpiar outcome para no contaminar otras simulaciones
        if hasattr(self.task, "_expected_outcome"):                     # Por si acaso limpiamos el expected_outcome
            self.task._expected_outcome = None

        self.task = None                                                # Ponemos que ya no tiene tarea asiganda el robot
        self.state = 'exhausted' if self.battery == 0 else 'available'  # Si se quedo sin batería lo ponemos a cero sino vuelve a estar disponinle 
        self.next_available = None                                      # Restauramos el nuevo valor de next_available 

    def next_time_available(self) -> float:
        """
        Returns the next time the robot will be available.

        :return: Time when the robot will be available.
        """
        if self.state in ('waiting', 'exhausted', 'finished'):
            return float('inf')
        elif self.state == 'busy':
            return float('inf') if self.next_available is None else self.next_available
        elif self.state == 'recharging':
            return self.next_available if self.next_available is not None else float('inf')
        elif self.state == 'available':
            return 0
        else:
            raise ValueError(f"Unknown robot state: {self.state}")

    def execute(self, state, action: Tuple[str, object]):
        """
        Executes a given action on the robot, updating its state and assigned task/station.

        :param state: Current simulation state.
        :param action: Action tuple (action_type, target).
        :return: Tuple(success, updated state).
        """
        tipo_accion, objetivo = action      # Desglosamos la tupla accion
        robot = state.robots[self.id]       # Cogemos el robot que lo ejecuta 

        if tipo_accion == "take_task":      # Si la accion era jacer una tarea 
            task = next((t for t in state.tasks if t.id == getattr(objetivo, "id", None)), objetivo)    # Cogemo aquella tarea con mismo id
            robot.task = task       # Se la asignamos al robot
            task.state = 'assigned' # Decimos que la tarea está asignada
            robot.state = 'busy'    # Ponemos el robot en estado ocupado

            duration = task.difficulty + random.uniform(0.0, 1.0)   # Calculamos la duración de la tarea 

            try:
                success = task.completion_function()    # Calculamos la ejecución esperada
            except Exception:
                logging.warning(f"EXECUTE: Hubo un error excepcion en la ejecucion la tarea {objetivo.id} se puso a True")
                success = True                          # Si hay algún error la ponemos a true

            task._expected_outcome = success                # Le indicamos el expected_outcome calculado
            robot.next_available = state.time + duration    # Decimos que el robot estará disponible cuando haya pasado la duracion de la ejecucuon
            task.time_assigned = state.time                 # Actualizamos el tiempo de asignacion de la tarea
            return success, state                           # Devolvemos el nuevo estado actualizado y el resultado de ejecutar

        elif tipo_accion in ("recharge", "recharge_at"):    # Si la tarea es de recarga
            robot.state = 'recharging'                      # Ponemos al robot como estado recargando
            robot.station = objetivo                        # Decimos que su estacion es la que se paso en la accion
            robot.next_available = state.time + 1.0         # Y estará disponible en el siguiente paso de ejecucion
            return True, state                              # Devolvemos true y en nuevo estado actualizado

        elif tipo_accion == "end":                          # Si el tipo de tarea es la de finalizar
            robot.state = 'finished'                        # Ponemos al robot en estado finalizado
            robot.task = None                               # No tiene ninguna tarea asignada
            robot.station = None                            # Tampoco tiene una estacion
            robot.next_available = float('inf')             # Ponemos el tiempo disponible a inf
            logging.debug(f"EXECUTE: Robot {robot.id} ejecuta 'end' -> state=finished next_available=inf")
            return False, state                             # Devolvemos False y el nuevo estado actualizado 

        else:                                               # Si recibimos cualquier otra tarea lanzamos un error
            raise ValueError(f"Unknown action: {tipo_accion}")

    def update_actions(self, state: Any, tasks: List[Task], stations: List[Any], battery_min: float = 30) -> None:
        """
        Updates the list of possible actions for the robot based on its current state.

        :param state: Current simulation state.
        :param tasks: List of all tasks.
        :param stations: List of all stations.
        :param battery_min: Minimum battery level before recharging.
        """
        self.actions.clear()
        tareas_to_do = [task for task in tasks if task.state not in ("completed", "expired")]

        if len(tareas_to_do) == 0 or getattr(state, "budget", 0) <= 0:
            if self.state not in ('finished', 'exhausted'):
                self.actions.append(("end", self))
                logging.debug(f"update_actions: Robot {self.id} añade ('end', self) porque no hay tareas o budget<=0.")
            else:
                logging.debug(f"update_actions: Robot {self.id} está {self.state} -> no añade 'end'.")
            return

        if self.state in ['exhausted', 'finished', 'busy']:
            logging.debug(f"update_actions: Robot {self.id} en estado '{self.state}' -> sin acciones normales.")
            return

        if self.state == 'recharging':
            if getattr(self, "station", None) is not None:
                self.actions.append(("recharge", self.station))
        elif self.state == 'waiting':
            if getattr(self, "task", None) is not None:
                self.actions.append(("wait", self.task))
        elif self.state == 'available' and getattr(self, "battery", 0) > 0:
            for task in tasks:
                if task.state == 'unassigned':
                    self.actions.append(("take_task", task))
            if getattr(self, "station", None) is None and getattr(self, "battery", 0) < battery_min:
                for station in stations:
                    self.actions.append(("recharge_at", station))

        logging.debug(f"update_actions: Robot {self.id} acciones finales: {[ (a[0], getattr(a[1],'id',str(a[1]))) for a in self.actions ]}")

    def clone(self) -> 'Robot':
        """
        Returns a copy of the robot with the same ID, speed, battery, and position.

        :return: A cloned Robot instance.
        """
        return Robot(
            id=self.id,
            speed=self.speed,
            battery=self.battery,
            position=self.position
        )
    
    def print(self) -> None:
        """
        Prints the current state and assignment of the robot.
        """
        print(f"ROBOT ID: {self.id} | Speed: {self.speed} | "
              f"State: {self.state} | Battery: {self.battery} | "
              f"Assigned Task: {self.task.id if self.task else 'None'} | "
              f"Assigned Station: {self.station.id if self.station else 'None'}")
