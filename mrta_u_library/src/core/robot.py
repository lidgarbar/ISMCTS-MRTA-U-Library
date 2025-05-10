import numpy as np
import random
from .task import Task
from typing import List, Tuple, Any
#from .station import Station



class Robot:
    """
    Clase que representa un robot en el entorno de simulación.
    """
    def __init__(self, id: int, position: tuple, speed: float, battery: float) -> None:
        self.id = id
        self.position = position
        self.speed = speed
        self.state = 'available'
        self.battery = battery
        self.task = None
        self.station = None  # Estación de carga asignada al robot 
        self.actions: List[Tuple[str, object]] = []  # Acciones disponibles, ej= ("move_to_task", task), ("recharge", station), ("end", None)

    def print(self) -> None:
        """
        Imprime el estado actual del robot.
        """
        print(f"ROBOT ID: {self.id} | Position: {self.position} | Speed: {self.speed} | "
            f"State: {self.state} | Battery: {self.battery} | "
            f"Assigned Task: {self.task.id if self.task else 'None'} | "
            f"Assigned Station: {self.station.id if self.station else 'None'}")

    def update_robot_state(self, state: str) -> None:
        """
        Actualiza el estado del robot.
        """
        if self.task and self.has_completed_task():
             self.finish_task()
        elif self.battery <= 0:
            self.state = 'exhausted'
        
    def move_towards_task(self) -> None:
        """
        Mueve el robot hacia la tarea o estación asignada y actualiza la batería.
        """
        if not self.task and not self.station:
            return  # No hay tareas ni estaciones asignadas

        goal = self.task.position if self.task else self.station.position

        if goal == self.position:
            if self.station:
                self.state = 'recharging'
            else:
                self.state = 'busy'
            return

        direction = np.array(goal) - np.array(self.position)
        distance = np.linalg.norm(direction)

        if distance > 0:
            normalized_direction = direction / distance
            movement_vector = normalized_direction * self.speed
            new_position = np.array(self.position) + movement_vector

            # Actualiza posición
            self.position = tuple(new_position)

            # Desgaste de batería proporcional a la distancia recorrida
            consumo_por_unidad = 0.1  # Puedes ajustar este valor
            energia_gastada = np.linalg.norm(movement_vector) * consumo_por_unidad
            self.battery -= energia_gastada

            # Verifica si la batería se agotó
            if self.battery <= 0:
                self.battery = 0
                self.state = 'exhausted'

    def has_completed_task(self) -> bool:
        """
        Verifica si el robot ha completado la tarea asignada.
        """
        return self.task.state == 'completed' 

    def finish_task(self) -> None:
        """
        Marca la tarea como completada o fallida, la elimina del robot y ajusta la batería según el coste.
        """
        if self.task:
            # Consumo aleatorio basado en el coste energético de la tarea
            base_cost = self.task.difficulty # valor por defecto si no existe
            random_factor = random.uniform(0.8, 1.2)  # variación del 80% al 120%
            consumo = base_cost * random_factor

            self.battery -= consumo
            if self.battery < 0:
                self.battery = 0

            if self.task.state == 'completed':
                self.state = 'available'
                self.task.time_assigned = 0
                self.task.time_completed = self.task.time_assigned
                self.task = None

            elif self.task.state == 'failed':
                self.state = 'available'
                self.task.time_assigned = 0
                self.task = None

    def is_busy(self) -> bool:
        """
        Verifica si el robot está ocupado realizando una tarea.
        """
        return self.state == 'busy'

    
    def next_time_available(self) -> float:
        """
        Devuelve el tiempo estimado en que el robot estará disponible para una nueva tarea.
        """
        match self.state:
            case 'busy' | 'waiting' | 'exhausted' | 'finished':
                return float('inf')  # Tiempo indeterminado si está realizando una tarea o esperando
            case 'recharging':
                if self.station.recharge(self):
                    return float('inf')  # Tiempo indeterminado si está recargando
                else:
                    self.state = 'available'
                    self.station = None
                    return 0  # Si la estación no puede recargar, el robot estará disponible inmediatamente)
            case 'available':
                return 0  # Disponible inmediatamente si no está ocupado y la batería está llena
            case _:
                raise ValueError(f"Estado desconocido del robot: {self.state}")

    def update_actions(self, world: Any, tasks: List[Task], stations: List[Any]) -> None:
            """
            Actualiza las acciones disponibles para el robot según su estado actual.
            """
            self.actions.clear()

            if self.state != 'exhausted':
                if self.state == 'recharging':
                    self.actions.append(("recharge", self.station))

                elif self.state == 'busy':
                    self.actions.append(("move_to_task", self.task))

                elif self.state == 'waiting':
                    self.actions.append(("wait", None))

                elif self.state == 'available':
                    for task in tasks:
                        if not world.is_task_assigned(task) and not task.state== 'completed':
                            self.actions.append(("move_to_task", task))

                    for station in stations:
                        self.actions.append(("go_to_station", station))
                
                self.actions.append(("end", None))  # Acción para terminar su ejecución

    
    def execute(self, action: Tuple[str, object]):
        """
        Ejecuta la acción seleccionada por el robot.
        """
        tipo_accion, objetivo = action

        if tipo_accion == "move_to_task":
            self.task = objetivo  # objetivo es una instancia de Task
            self.state = 'busy'

        elif tipo_accion == "go_to_station":
            self.station = objetivo  # objetivo es una instancia de Station
            self.state = 'recharging'

        elif tipo_accion == "wait":
            self.state = 'waiting'

        elif tipo_accion == "recharge":
            if self.station:
                self.station.recharge(self)  # Asumiendo que esta función actualiza la batería
                if self.battery >= 100:  # umbral de batería suficiente
                    self.state = 'available'
                    self.station = None

        elif tipo_accion == "end":
            self.state = 'finished'
            self.task = None
            self.station = None

        else:
            raise ValueError(f"Acción desconocida: {tipo_accion}")

                    
                    
                    