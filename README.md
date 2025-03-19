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

- **`TaskExecution`**: Defines how a robot executes a task and obtains the result.

  ```python
  class TaskExecution(ABC):
      @abstractmethod
      def execute(self, robot: 'Robot', task: 'Task') -> bool:
          pass
  ```

  - **Parameters:**
    - `robot`: The robot executing the task.
    - `task`: The task to be executed.
  - **Returns:**
    - `bool`: Success or failure of task execution.

- **`ProbabilisticTaskExecution`**: Extends `TaskExecution` to allow different probability models for task success.

  ```python
  class ProbabilisticTaskExecution(TaskExecution):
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

- **`TaskSelectionStrategy`**: Defines how a robot selects a task to execute.

  ```python
  class TaskSelectionStrategy(ABC):
      @abstractmethod
      def select_task(self, robot: 'Robot', tasks: list['Task']) -> 'Task':
          pass
  ```

  - **Parameters:**
    - `robot`: The robot selecting a task.
    - `tasks`: A list of available tasks.
  - **Returns:**
    - `Task`: The selected task.

- **`UncertaintyHandling`**: Strategy for handling uncertainty in task allocation.

  ```python
  class UncertaintyHandling(ABC):
      @abstractmethod
      def handle(self, task: 'Task') -> None:
          pass
  ```

  - **Parameters:**
    - `task`: The task for which uncertainty is handled.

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
  ```

  - **Attributes:**
    - `id`: Unique identifier.
    - `position`: Current position as a tuple (x, y).
    - `battery`: Battery level.
    - `assigned_task`: Task currently assigned to the robot.

- **`Task`**: Defines a task.
  ```python
  class Task:
      def __init__(self, id: int, location: tuple[int, int], duration: int, priority: int):
          self.id = id
          self.location = location
          self.duration = duration
          self.priority = priority
          self.success_probability = None
  ```
  - **Attributes:**
    - `id`: Unique identifier.
    - `location`: Position as a tuple (x, y).
    - `duration`: Estimated duration of the task.
    - `priority`: Task priority level.
    - `success_probability`: Optional probability of task completion.

### **Implemented Algorithms**

- **`GreedyAlgorithm`**: Assigns tasks based on simple criteria like distance or priority.
- **`AuctionAlgorithm`**: Implements an auction where robots bid for tasks.
- **`ISMCTSAlgorithm`**: Uses the Monte Carlo Tree Search algorithm to evaluate decisions under uncertainty.
