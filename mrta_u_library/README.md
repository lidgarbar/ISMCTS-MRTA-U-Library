# MRTA+U Task Allocation Library

## Prioridad tareas a realizar

Cosas a realizar: algoritmos+tablita de metricas+meter k2 a recompensa( num_supervivientes/entre los totales)+ quitar budget y tareas (siempre finalicen)

1. Aplicar los algoritmos.
2. Añadir codigo para empezar las pruebas, experimentos (params) con las metricas obtenidas (num_tareas completadas, num_robots fin, num_robots exhaustos) tablita de metricas
3. Meter un K2 a la función de recompensa
4. Hacer que todos los robots finalicen.
5. Comparar la ejecución con los de la implementación de Ignacio para ver que sale los mismos resultados.

## Tareas en paralelo

- Definir como se realizan las métricas y estadísticas despues de ejecutar.

## Ideas

## Description

This library provides a flexible, object-oriented implementation to solve the **Multi-Robot Task Allocation with Uncertainty (MRTA+U)** problem. It compares different task allocation algorithms, including **Greedy, Auction, and ISMCTS**, allowing performance evaluation in various environments.

## Architecture

The library is designed with a modular structure based on interfaces to allow extensibility and adaptability to different scenarios.

### **Interfaces**

The following interfaces define the general behavior of key components:

- **`Simulation`**: Defines the contract for any simulation implementation, managing simulation steps and agent actions.

```python
class Simulation(ABC):
    @abstractmethod
    def sim(self, state: 'State', world: 'WorldInterface', first:bool) -> None:
        pass
```

- **Methods:**
  - `sim(self, state: 'State', world: 'WorldInterface', first:bool) -> None`: Executes a simulation step, taking in a `WorldInterface` instance, state instance and if it is the first run, and returns nothing.

### **Concrete Classes**

The following classes implement the interfaces and represent specific system elements:

- **`Robot`**: Represents a robot.

  ```python
  class Robot():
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
  ```

  - **Attributes:**
    - `id`: Unique identifier.
    - `speed`: Speed of the robot.
    - `state`: Defines if the robot is busy, available, finished, executing, recharging or exhasusted.
    - `position`: Current position as a tuple (x, y).
    - `battery`: Battery level.
    - `task`: Task currently assigned to the robot.
    - `station`: Assignated station to recharge the robot.
    - `next_available`: Used qhen it is executing to see when will be available-
    - `actions`: Tuple of a string defining the action to do and the object (Task, Station, Robot, None) who is objective.

- **`Task`**: Defines a task.

  ```python
  class Task:
    def __init__(self, id: int, position: Tuple[float, float], difficulty: float = 1.0,
                 num_robots: int = 1, completion_function: Callable = None,
                 time_deadline: float = 100.0, state: str= 'unassigned') -> None:
        self.id = id
        self.position = position
        self.difficulty = difficulty
        self.num_robots = num_robots
        self.completion_function = completion_function or (lambda: np.random.rand() < 0.5)
        self.state = state
        self.assigned_robots = []
        self.time_assigned  = 0.0
        self.time_completed = 0.0
        self.time_deadline  = time_deadline
  ```

  - **Attributes:**
    - `id`: Unique identifier.
    - `position`: Position as a tuple (x, y).
    - `difficulty`: Complexity of the task used to calculate the random duration of solving the task.
    - `state`: Defines if the task is being handle or not or if it is waiting for more robots to come.
    - `completion_function`: Optional probability or function wich defines the task completion.
    - `num_robots`: Number of robots needed to complete the task.
    - `assigned_robots`: List with the robots assigned to this task.
    - `time_assigned`: Time where the task has been assigned.
    - `time_completed`: Time where the task was completed.
    - `time_deadline`: Deadline wich defines before what time should this task be solve.

- **`State`**: Defines the state of the enviroment, managing information about agents, tasks, and system time.

  ```python
  class State():
    def __init__(self,id: int,robots: List[object],tasks: List[object],time: float,step: int,budget: float = 100.0):
        self.id = id
        self.robots = robots
        self.tasks = tasks
        self.time = time
        self.step = step
        self.budget = budget

  ```

  - **Attributes:**

    - `id`: Unique identifier.
    - `time`: The current time of the system.
    - `task`: A list wich contains the current tasks.
    - `robots`: A list wich contains the current robots.
    - `step`: Defines the time step between each run.
    - `budget`: Defines the computational budget we have to run the algorithms.

- **`World Class`** represents the environment where robots and tasks interact. It manages agents, tasks, and time progression.

  ```python
  class World(ABC):
    def __init__(self, agents: list, tasks: list, environment: dict):
        self.agents = agents
        self.tasks = tasks
        self.environment = environment
        self.state = State(
            id=0,
            time=0,
            task_states={task.id: 'waiting' for task in tasks},
            robot_states={agent.id: 'free' for agent in agents}
        )

    def get_time(self) -> float:
        return self.state.get_time()

    def is_task_assigned(self, task_id: int) -> bool:
        return self.state.is_task_assigned(task_id)

    def get_task_state(self, task_id: int) -> dict:
        return self.state.get_task_state(task_id)

    def is_agent_busy(self, agent_id: int) -> bool:
        return self.state.is_agent_busy(agent_id)

    def get_agent_state(self, agent_id: int) -> dict:
        return self.state.get_agent_state(agent_id)

    @abstractmethod
    def command(self, agent_id: int, action: any):
        pass

    @abstractmethod
    def get_budget(self) -> float:
        pass

    @abstractmethod
    def get_all_agents(self) -> list:
        pass

    @abstractmethod
    def get_all_tasks(self) -> list:
        pass

  ```

  - **Attributes:**

    - `agents`: List of robots.
    - `tasks`: List of tasks.
    - `environment`: Dictionary containing environment properties.
    - `state`: Instance of `State` class used to manage simulation time, task states, and robot states.

  - **Methods:**
    - `get_time() -> float`: Returns the current simulation time.
    - `is_task_assigned(task_id: int) -> bool`: Checks if a task is assigned.
    - `get_task_state(task_id: int) -> dict`: Retrieves the task's state.
    - `is_agent_busy(agent_id: int) -> bool`: Checks if an agent is busy.
    - `get_agent_state(agent_id: int) -> dict`: Retrieves the agent's state.
    - `command(agent_id: int, action: any)`: Executes an action for an agent.
    - `get_budget() -> float`: Returns the current budget of the world.
    - `get_all_agents() -> list`: Retrieves the list of all agents in the world.
    - `get_all_tasks() -> list`: Retrieves the list of all tasks in the world.

- **`Simulation Class`**: Responsible for running the simulation by updating agent states and executing actions.

  ```python
  class Simulation:
      def __init__(self, world: World):
          self.world = world  # Reference to the world instance

      def run(self, max_steps: int):
          pass

      def step(self):
        pass

      def get_available_actions(self, agent_id: int) -> list:
        pass

      def select_action(self, actions: list):
        pass
  ```

- **Methods:**

  - `run(max_steps: int)`: Runs the simulation for `max_steps` steps.
  - `step()`: Executes one step in the simulation, updating agent states.
  - `get_available_actions(agent_id: int) -> list`: Returns available actions for agent `agent_id`.
  - `select_action(actions: list)`: Selects an action using a default policy (random selection).

- **`Log Class`**: Recording simulation events with timestamps and relevant details.

```python
class Log:
    def __init__(self):
        self.events = []

    def add_event(self, timestamp: float, event_type: str, details: dict):
        self.events.append({
            "timestamp": timestamp,
            "event_type": event_type,
            "details": details
        })

    def get_events(self) -> list:
        return self.events

    def clear(self):
        self.events = []
```

- **Methods:**
  - `add_event(timestamp: float, event_type: str, details: dict)`: Adds an event to the log.
  - `get_events() -> list`: Retrieves the list of logged events.
  - `clear()`: Clears the log.

### **Implemented Algorithms**

- **`GreedyAlgorithm`**: Assigns tasks based on simple criteria like distance or priority.
- **`AuctionAlgorithm`**: Implements an auction where robots bid for tasks.
- **`ISMCTSAlgorithm`**: Uses the Monte Carlo Tree Search algorithm to evaluate decisions under uncertainty.
