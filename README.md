# MRTA+U Task Allocation Library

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

- **`ProbabilisticTaskExecution`**: Allow different probability models for task success.

  ```python
  class ProbabilisticTaskExecution(ABC):
      @abstractmethod
      def execute_with_probability(self, robot: 'Robot', task: 'Task', probability_function: callable) -> bool:
          pass
  ```

  - **Parameters:**
    - `robot`: The robot executing the task.
    - `task`: The task to be executed.
    - `probability_function`: A function modeling the probability of successful execution.
  - **Returns:**
    - `bool`: Success or failure of task execution based on probability.

- **`BatteryManagement`**: Manages battery recharging at charging stations.

  ```python
  class BatteryManagement(ABC):
      @abstractmethod
      def recharge(self, robot: 'Robot') -> None:
          pass
  ```

  - **Parameters:**
    - `robot`: The robot whose battery needs recharging.

- **`UncertaintyHandling`**: Strategy for handling uncertainty in robots.

  ```python
  class UncertaintyHandling(ABC):
      @abstractmethod
      def handle(self, robot: 'Robot') -> None:
          pass
  ```

  - **Parameters:**
    - `robot`: The robot for which uncertainty is handled.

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
      def __init__(self, id: int, location: tuple[int, int], duration: int, number_of_robots:int):
          self.id = id
          self.location = location
          self.duration = duration
          self.state_task = priority
          self.success_probability = None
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

### **Implemented Algorithms**

- **`GreedyAlgorithm`**: Assigns tasks based on simple criteria like distance or priority.
- **`AuctionAlgorithm`**: Implements an auction where robots bid for tasks.
- **`ISMCTSAlgorithm`**: Uses the Monte Carlo Tree Search algorithm to evaluate decisions under uncertainty.
