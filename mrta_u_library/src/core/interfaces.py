import numpy as np
from typing import List, Dict, Any, Callable
from abc import ABC, abstractmethod
from .state import State
from .robot import Robot
from .task import Task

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



class SimulationInterface(ABC):
    @abstractmethod
    def simulate_world(self, world: 'WorldInterface', parameters: dict) -> 'WorldInterface':
        """Simulate the world evolution."""
        pass

    @abstractmethod
    def simulate_task(self, robot: 'Robot', task: 'Task', function: callable) -> bool:
        """Simulate the execution of a task with a robot."""
        pass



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
    def get_task_state(self, task_id: int) -> dict:
        """Retrieves the task's state."""
        pass

    @abstractmethod
    def is_agent_busy(self, agent_id: int) -> bool:
        """Checks if an agent is busy."""
        pass

    @abstractmethod
    def get_agent_state(self, agent_id: int) -> dict:
        """Retrieves the agent's state."""
        pass

    @abstractmethod
    def command(self, agent_id: int, action: Any):
        """Executes an action for an agent."""
        pass

    @abstractmethod
    def get_budget(self) -> float:
        """Returns the current budget of the world."""
        pass

    @abstractmethod
    def get_all_agents(self) -> List[Robot]:
        """Retrieves the list of all agents in the world."""
        pass

    @abstractmethod
    def get_all_tasks(self) -> List[Task]:
        """Retrieves the list of all tasks in the world."""
        pass

    @abstractmethod
    def update_world(self):
        """Simulates the world's evolution over a time step."""
        pass

class StationInterface(ABC):
    @abstractmethod
    def recharge(self, robot: 'Robot') -> None:
        pass

class MovementStrategy(ABC):
    @abstractmethod
    def move(self, robot: 'Robot', destination: tuple[int, int]):
        pass

'''
class EnvironmentGenerator(ABC):
    @abstractmethod
    def generate_environment(self, robots: list['Robot'], tasks: list['Task'], num_charging_stations: int, dimension: str) -> 'Environment':
        pass
'''