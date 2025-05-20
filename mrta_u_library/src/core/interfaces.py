import numpy as np
from typing import List, Dict, Any, Callable
from abc import ABC, abstractmethod

'''
La idea es tener un stado que refleje y contenga todo lo importante sobre el mundo 
Tener una clase simulación que dado un estado lo modifique y actualice. Las acciones a realizar por el robot
son un set definido, ir a una tarea, ir a la estación de carga, esperar en una tarea, cargar la batería.
Y la clase mundo es la encargada de hacer uso de la simualación para ir actualizando el mundo 
'''

class Simulation(ABC):
    @abstractmethod
    def sim(self, state: 'State'):
        "Simulate one step of the wprld and modifies"



class WorldInterface(ABC):
    @abstractmethod
    def get_time(self) -> float:
        """Returns the current simulation time."""
        pass

    @abstractmethod
    def is_task_assigned(self, task_id: int) -> bool:
        """Checks if a task is assigned."""
        pass

    @abstractmethod
    def is_agent_busy(self, agent_id: int) -> bool:
        """Checks if an agent is busy."""
        pass

    @abstractmethod
    def get_all_agents(self) -> List[Any]:
        """Retrieves the list of all agents in the world."""
        pass

    @abstractmethod
    def get_all_tasks(self) -> List[Any]:
        """Retrieves the list of all tasks in the world."""
        pass

class StationInterface(ABC):
    @abstractmethod
    def recharge(self, robot: Any) -> None:
        pass

class MovementStrategy(ABC):
    @abstractmethod
    def move(self, robot: Any, destination: tuple[int, int]):
        pass
