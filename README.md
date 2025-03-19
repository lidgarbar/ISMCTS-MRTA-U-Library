# MRTA+U Task Allocation Library

## Prioridad tareas a realizar

1. Añadir interfaz sim -> devuelve mundo actualizado. Ponerlo con parametros para que el world lo utilice tambien. Para definir las probabilidades es importante que sea paramétrico. Definir input y output.
2. Añadir interfaz world.
3. Añadir clase log para ir guardando los eventos.
4. Realizar la implementación del world.
5. Realizar la implementación del sim.
6. Aplicar los algoritmos.
7. Realizar el solver.
8. Comparar la ejecución con los de la implementación de Ignacio para ver que sale los mismos resultados.

## Tareas en paralelo

- Intentar generar un log (con el algoritmo usado) con el histórico despues de que el solver acabe, lo usaremos posteriormente para sacar las métricas y generar una visualización.
- Definir como se realizan las métricas y estadísticas despues de ejecutar.
- Realizar las simulación haciendo uso del log y el histórico.
- Realizar el generador de escenarios.

## Ideas

- Definir eventos con marcas de tiempo para que cada vez que sea haga algo con el solver. Y se use marcas de tiempo para meterlo en el histórico.

## Description

This library provides a flexible, object-oriented implementation to solve the **Multi-Robot Task Allocation with Uncertainty (MRTA+U)** problem. It compares different task allocation algorithms, including **Greedy, Auction, and ISMCTS**, allowing performance evaluation in various environments.

## Architecture

The library is designed with a modular structure based on interfaces to allow extensibility and adaptability to different scenarios.

### **Interfaces**

The following interfaces define the general behavior of key components:

- **`MovementStrategy`**: Defines how a robot moves in the environment.

  ```python
  class MovementStrategy(ABC):
      @abstractmethod
      def move(self, robot: 'Robot', destination: tuple[int, int]):
          pass
  ```

  - **Parameters:**
    - `robot`: The robot to move.
    - `destination`: A tuple representing the target position.

- **`BatteryManagement`**: Manages battery recharging at charging stations.

  ```python
  class BatteryManagement(ABC):
      @abstractmethod
      def recharge(self, robot: 'Robot') -> None:
          pass
  ```

  - **Parameters:**
    - `robot`: The robot whose battery needs recharging.

- **`EnvironmentGenerator`**: Defines how the environment is generated, specifying the number of robots, tasks, charging stations, and whether it is 2D or 3D.

  ```python
  class EnvironmentGenerator(ABC):
      @abstractmethod
      def generate_environment(self, robots: list['Robot'], tasks: list['Task'], num_charging_stations: int, dimension: str) -> 'Environment':
          pass
  ```

  - **Parameters:**
    - `robots`: List of robots to be placed in the environment.
    - `tasks`: List of tasks to be placed.
    - `num_charging_stations`: Number of charging stations.
    - `dimension`: Specifies whether the environment is 2D or 3D.
  - **Returns:**
    - `Environment`: The generated environment instance.

- **`SimulationInterface`**: Defines the contract for any simulation implementation, managing simulation steps and agent actions.

```python
class SimulationInterface(ABC):
    @abstractmethod
    def simulate_world(self, world: 'WorldInterface', parameters: dict) -> 'WorldInterface':
        pass

    @abstractmethod
    def simulate_task(self, robot: 'Robot', task: 'Task', function: callable) -> bool:
        pass
```

- **Methods:**
  - `simulate(world: WorldInterface, parameters: dict) -> WorldInterface`: Executes a simulation step, taking in a `WorldInterface` instance and simulation parameters, and returns an updated `WorldInterface`.
  - `simulate_task(robot: Robot, task: Task, function: callable) -> bool`: Simulates task execution using a given function.

### **Concrete Classes**

The following classes implement the interfaces and represent specific system elements:

- **`Robot`**: Represents a robot.

  ```python
  class Robot:
      def __init__(self, id: int, position: tuple[int, int], battery: int):
          self.id = id
          self.position = position
          self.battery = battery
          self.assigned_task = None
          self.state_robot = None
  ```

  - **Attributes:**
    - `id`: Unique identifier.
    - `position`: Current position as a tuple (x, y).
    - `battery`: Battery level.
    - `assigned_task`: Task currently assigned to the robot.
    - `state_robot`: Defines if the robot is busy, free or exhasusted.

- **`Task`**: Defines a task.

  ```python
  class Task:
      def __init__(self, id: int, location: tuple[int, int,int], duration: int, number_of_robots:int):
          self.id = id
          self.location = location
          self.duration = duration
          self.state_task = priority
          self.number_of_robots= number_of_robots
  ```

  - **Attributes:**
    - `id`: Unique identifier.
    - `location`: Position as a tuple (x, y).
    - `duration`: Estimated duration of the task.
    - `state_task`: Defines if the task is being handle or not or if it is waiting for more robots to come.
    - `success_probability`: Optional probability of task completion.
    - `number_of_robots`: Number of robots needed to complete the task.

- **`State`**: Defines the state of the enviroment, managing information about agents, tasks, and system time.

  ```python
  class State:
    def __init__(self, id: int, time: float, task_states: dict[int, str], robot_states: dict[int, str]):
        self.id = id
        self.time = time
        self.task_states = task_states  # Mapping of task ID to task state
        self.robot_states = robott_states  # Mapping of agent ID to agent state

  ```

  - **Attributes:**

    - `id`: Unique identifier.
    - `time`: The current time of the system.
    - `task_states`: A dictionary where the key is the task ID and the value is the task state (e.g., 'assigned', 'waiting', etc.).
    - `robot_states`: A dictionary where the key is the agent ID and the value is the agent state (e.g., 'free', 'busy', 'exhausted').

  - **Methods:**
    - `get_time() -> float`: Returns the current time in seconds.
    - `is_task_assigned(task_id: int) -> bool`: Returns `True` if task `task_id` is assigned.
    - `get_task_state(task_id: int) -> dict`: Returns the actual state of task `task_id`.
    - `is_agent_busy(agent_id: int) -> bool`: Returns `True` if agent `agent_id` is busy.
    - `get_agent_state(agent_id: int) -> dict`: Returns the actual state of agent `agent_id`.
    - `get_last_outcome(agent_id: int) -> any`: Returns the result of the last action executed by agent `agent_id`.
    - `is_agent_available(agent_id: int) -> bool`: Returns `True` if agent `agent_id` is available.
    - `command(agent_id: int, action: any)`: Commands agent `agent_id` to execute action `action`.

- **`Solver`**:Implements the IS-MCTS algorithm for agent action planning.

```python
  class Solver:
    def __init__(self, budget: float):
        self.budget = budget
        self.tree = None
```

- **Attributes:**

  - `budget`: The computation budget (delta) for running IS-MCTS.
  - `tree`: Placeholder for the decision tree structure used by the solver.

- **Methods:**

  - `run(tau, delta, world)`: Runs IS-MCTS with a computation budget `delta` on the state `world`.
  - `updateRoot(agent_id, action, outcome)`: Updates the decision tree root for agent `agent_id` with the result of `action`.
  - `getBestAction(agent_id, state) -> any`: Returns the best action for agent `agent_id` in the current state.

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
          """Runs the simulation for a specified number of steps."""
          for _ in range(max_steps):
              self.step()

      def step(self):
          """Executes one step in the simulation by updating agent states."""
          for agent in self.world.agents:
              if agent.state_robot != "busy":
                  available_actions = self.get_available_actions(agent.id)
                  if available_actions:
                      action = self.select_action(available_actions)
                      self.world.command(agent.id, action)
          self.world.time += 1

      def get_available_actions(self, agent_id: int) -> list:
          """Retrieves the list of available actions for a given agent."""
          return []  # Define logic for available actions

      def select_action(self, actions: list):
          """Selects an action using a default policy (random selection)."""
          import random
          return random.choice(actions) if actions else None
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
