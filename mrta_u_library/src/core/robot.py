import random
from .task import Task
from typing import List, Tuple, Any

class Robot:
    def __init__(self, id: int, speed: float, battery: float, position: Tuple[int,int]) -> None:
        self.id = id
        self.speed = speed
        self.state = 'available'
        self.battery = battery
        self.task = None
        self.station = None
        self.position: Tuple[int, int] = position
        self.next_available=0
        self.actions: List[Tuple[str, object]] = []

    def print(self) -> None:
        """
        Imprime el estado actual del robot.
        """
        print(f"ROBOT ID: {self.id} | Speed: {self.speed} | "
              f"State: {self.state} | Battery: {self.battery} | "
              f"Assigned Task: {self.task.id if self.task else 'None'} | "
              f"Assigned Station: {self.station.id if self.station else 'None'}")

    def update_robot_state(self, state: str) -> None:
        """
        Actualiza el estado del robot.
        """
        if self.task and self.has_completed_task():
            self.finish_task(state)
        elif self.battery <= 0:
            self.state = 'exhausted'

    def has_completed_task(self) -> bool:
        """
        Verifica si el robot ha completado la tarea asignada.
        """
        return self.task.state == 'completed' or 'failed'

    def finish_task(self,state) -> None:
        """
        Marca la tarea como completada o fallida, la elimina del robot y ajusta la batería según el coste.
        """
        if self.task:
            base_cost = self.task.difficulty
            random_factor = random.uniform(2.5, 6)
            consumo = base_cost * random_factor 
            self.available= state.time+consumo
            self.battery -= consumo
            self.task.time_completed = state.time+consumo
            if self.battery < 0:
                self.battery = 0
                self.state='exhausted'
                self.task.time_completed = 0

            self.state = 'executing'

    def update_availability(self, state):
        if self.available<= state.time:
            self.state='available'
            self.available=0
            self.task=None




    def is_busy(self) -> bool:
        return self.state == 'busy'

    def next_time_available(self) -> float:
        if self.state in ('busy', 'waiting', 'exhausted', 'finished'):
            return float('inf')
        elif self.state == 'recharging':
            if self.station.recharge(self):
                return float('inf')
            else:
                self.state = 'available'
                self.station = None
                return 0
        elif self.state == 'available':
            return 0
        elif self.state== 'executing':
            return self.available
        else:
            raise ValueError(f"Estado desconocido del robot: {self.state}")

    def update_actions(self,  state: Any, tasks: List[Task], stations: List[Any], battery_min: float=10) -> None:
        self.actions.clear()
        tareas_to_do = [task for task in state.tasks if task.state not in ("completed", "expired")]

        
        if self.state not in [ 'exhausted','finished'] :
           
            
            if self.state == 'recharging':
                self.actions.append(("recharge", self.station))

            elif self.state == 'busy':
                if self.task:
                    self.actions.append(("complete_task", self.task))

            elif self.state == 'waiting':
                self.actions.append(("wait", self.task))

            elif self.state == 'available' and self.battery > 0 :
                for task in tasks:
                    if task.state == 'unassigned':
                        self.actions.append(("take_task", task))
                if self.station is None and self.battery < battery_min:
                    for station in stations:
                        if station.state == 'available':
                            self.actions.append(("recharge_at", station))
            elif self.state == 'executing':
                self.actions.append(("execute",self.task))

            # Si no hay tareas para realizar o se ha superado el budget finalizamos 
            if (len(tareas_to_do)==0 or state.budget<=0 ):
                self.actions.clear()
                self.actions.append(("end", self))
            

    def execute(self, state, action: Tuple[str,object]):
        tipo_accion, objetivo = action
        if tipo_accion == "take_task":
            self.task  = objetivo
            objetivo.state  = 'assigned'
            self.state = 'busy'
        elif tipo_accion == "execute":
            self.update_availability(state)
            
        elif tipo_accion == "recharge_at":
            self.station = objetivo
            self.state = 'recharging'

        elif tipo_accion == "recharge":
            if self.station:
                self.station.recharge(self)
                if self.battery >= 100:
                    self.state = 'available'
                    self.station = None

        elif tipo_accion == "complete_task":
            if self.task:
                self.task.state = 'completed'
                self.finish_task(state)

        elif tipo_accion == "wait":
            self.state = 'waiting'

        elif tipo_accion == "end":
            self.state = 'finished'
            self.task = None
            self.station = None

        else:
            raise ValueError(f"Acción desconocida: {tipo_accion}")

    def clone(self) -> 'Robot':
        """
        Devuelve una copia del robot.
        """
        return Robot(
            id=self.id,
            speed=self.speed,
            battery=self.battery,
            position=self.position
        )