# MRTA+U Task Allocation Library

## Description

This library provides a flexible, object-oriented implementation to solve the **Multi-Robot Task Allocation with Uncertainty (MRTA+U)** problem. It implements and compares three task allocation algorithms:

- **Greedy** — simple rule-based assignment (nearest deadline).
- **Random** — picks available actions uniformly at random.
- **ISMCTS** — Information Set Monte Carlo Tree Search adapted for stochastic task outcomes.

It is meant for experimentation, evaluation and comparison of algorithms in customizable worlds (tasks, robots, charging stations and deadlines).

---

## Project layout

```
mrta_u_library/
  ├─ src/
  │   ├─ mrta_u_library/
  │   │   ├─ algorithms/        # Greedy, Random, ISMCTS, helpers & run_experiments
  │   │   ├─ core/              # Task, Robot, State, World, Station, Node, interfaces
  │   │   ├─ main.py            # CLI entry point (mrta-u)
  │   │   └─ ...
  ├─ experiments/               # experiment log files and experiments_results.xlsx
  ├─ setup.py
  ├─ requirements.txt
  └─ README.md
```

---

## Installation

Recommended: create and activate a virtual environment.

Install the package in editable mode (so you can modify source code and re-run without reinstalling):

```bash
pip install -e .
```

Notes:

- `setup.py` exposes a console script `mrta-u` (entry point `mrta_u_library.main:main`).
- If you have import errors like `ModuleNotFoundError: No module named 'mrta_u_library.src'` ensure you run the command from the repository root and that `pip install -e .` completed successfully.

---

## Requirements

Minimum key dependencies (also in `requirements.txt`):

```
pandas>=2.0.0
openpyxl>=3.1.0
```

(See `requirements.txt` for the full list.)

---

## Interfaces (short)

The codebase is interface-driven. The most important interfaces are:

### `Simulation`

```python
class Simulation(ABC):
    @abstractmethod
    def sim(self, state: 'State', world: 'WorldInterface', first: bool = True) -> None:
        """
        :param state: State object to be simulated/advanced
        :param world: World/Environment instance (WorldInterface)
        :param first: If True, perform any first-run initialization (e.g. create trees)
        :returns: None
        """
```

### `WorldInterface`

```python
class WorldInterface(ABC):
    @abstractmethod
    def get_time(self) -> float: ...
    @abstractmethod
    def get_all_agents(self): ...
    @abstractmethod
    def get_all_tasks(self): ...
    # plus clone(), default_assignment_policy, etc.
```

### `StationInterface`, `MovementStrategy`, etc.

Interfaces are used to decouple concrete implementations (World, Station) from algorithms and simulation logic.

---

## Core data classes (short)

### `Robot`

- `id`, `speed`, `position`, `battery`, `state`, `task`, `station`, `next_available`, `actions`
- Methods:

  - `update_availability(state)` — perform transitions when `next_available <= state.time` (finish tasks, recharge).
  - `update_actions(state, tasks, stations)` — populate `self.actions`.
  - `execute(state, action)` — simulates the effect of a single action on the provided `state` (returns `(outcome, new_state)`).

### `Task`

- `id`, `position`, `difficulty`, `num_robots`, `completion_function`, `time_deadline`, `state`, `assigned_robots`, `time_assigned`, `time_completed`
- Methods:

  - `update_state(success, time=None)` — set `completed` or reset to unassigned
  - `update(state)` — check deadlines and expire tasks when needed

### `State`

- `id`, `time`, `step`, `budget`, `tasks`, `robots`, `stations`
- Methods:

  - `is_finished()` — returns whether simulation is finished
  - `log_print()` — human readable summary for logging
  - `clone()` — deep-copy (used by ISMCTS rollouts)

### `World`

- generator + helper methods, `state` and `clone()`. Provides `time_step`, random initial positions, and `task_completion_function` configuration.

---

## Algorithms implemented

- `Simulation_Greedy` (algorithms/greedy.py): select `take_task` with nearest deadline (or fallback action).
- `Simulation_Random` (algorithms/random.py): uniform random policy (prioritizes unassigned `take_task`).
- `Simulation_ISMCTS` (algorithms/ismcts.py): IS-MCTS with:

  - `tree_policy` (selection + expansion + partial simulation),
  - `default_policy` (rollout until terminal, avoids repeated `end`),
  - `backup` (propagate collaborative reward).

- Each algorithm logs its progress (INFO for high-level, DEBUG for internals).

---

## Logging format & metrics extraction

Logs produced by the simulation follow a consistent structure. Key lines parsed by `run_experiments.py`:

- State update line (example):

```
INFO ... State updated Greedy: STATE ID: 37 | Time: 37.0 | Step: 1 | Budget: 63.0  Robots: [...] Tasks: [...]
```

- Final line (example):

```
INFO ... Final Greedy No robots available: robots finished = 0, robots exhausted = 5, tasks completed = 17, tasks expired = 1
```

`run_experiments.py` parses logs to extract per-algorithm metrics:

- `completed_tasks`, `expired_tasks`, `surviving_robots` (finished), `exausted_robots` (exhausted), `simulated_time`, `unassigned_tasks`.

**Important**: the parser depends on the exact phrases and numeric formats above. If you change log messages, update the parser regexes accordingly.

---

## Running batch experiments

Main experiment runner: `src/mrta_u_library/algorithms/run_experiments.py` (exposed via CLI `mrta-u`).

Example usage (from project root, after `pip install -e .`):

```bash
# run 3 experiments with 5 robots, 30 tasks and task difficulty 10, overwrite existing Excel
mrta-u --robots 5 --tasks 30 --difficulty 10 --runs 3 --overwrite
```

What it does:

- For each experiment it launches the three algorithms (ISMCTS, Greedy, Random).
- Writes one log file per experiment into `experiments/experiment_<timestamp>_<i>.log`.
- Aggregates the parsed metrics into `experiments/experiments_results.xlsx`.

Notes:

- If the Excel file does not exist, `run_experiments.py` creates it. Make sure `experiments/` exists and is writable.
- If you see `FileNotFoundError` when appending to Excel, ensure the first creation step completed and the path is correct.

---

## Troubleshooting / Common pitfalls

- **`ModuleNotFoundError` / wrong imports**:

  - Make sure you run `pip install -e .` from repository root.
  - Ensure `src/` layout is correct and `setup.py` includes `packages=find_packages(where=".", include=["mrta_u_library", "mrta_u_library.*"])`.
  - Use absolute imports from `mrta_u_library.*` inside package modules (avoid `mrta_u_library.src.*` or bare `core.*`).

- **Excel write errors**:

  - If the file does not exist and code tries to open in append mode, ensure your run code creates the file first or open with `mode='w'` for the first run.

- **Log parsing**:

  - The parser relies on specific phrases: `State updated`, `Final Greedy/Random/ISMCTS`, and exact metrics phrasing. If you customize log messages, update parser regexes.

---

## Tests

Run tests with pytest (from project root):

```bash
pytest -q
```

If you get import-related errors in tests, check package installation and `PYTHONPATH`. Preferred approach is `pip install -e .` before running tests.

---

## Contributing

- Add new algorithms in `src/mrta_u_library/algorithms`.
- Implements new world variants under `src/mrta_u_library/core/world.py` or new classes in `core/`.
- Keep `Simulation` API compatible (`sim(state, world, first)`).
- Add proper logging (INFO for high-level events, DEBUG for internals). Avoid non-ASCII special characters in debug logs (use ASCII-only messages) because logs are parsed.

---

## Future works

- Add new algorithm using the base of ISMCTS in `src/mrta_u_library/algorithms`.
- Implement tasks that needs more than one robot.
- Implement recharge function with the stations, right now it is not fully implemented.
- Implement movement strategy for the robots, right now we do not take that into account.

---

## License

This project is MIT licensed — see `LICENSE`.
