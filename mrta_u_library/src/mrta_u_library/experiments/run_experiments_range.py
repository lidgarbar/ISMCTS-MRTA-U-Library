import os
import sys
import time
import shutil
import logging
import pandas as pd
import re
from datetime import datetime

from ..core.world import World
from ..core.state import State
from ..algorithms.ismcts import Simulation_ISMCTS
from ..algorithms.greedy import Simulation_Greedy
from ..algorithms.random import Simulation_Random


# ===============================
#   LOGGER
# ===============================
def setup_logger(experiment_id, experiment_folder,verbose=True):
    log_file = os.path.join(experiment_folder, f"experiment_{experiment_id}.log")

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # limpiamos handlers previos
    for h in list(logger.handlers):
        logger.removeHandler(h)

    file_handler = logging.FileHandler(log_file, mode="w", encoding="utf-8")
    file_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
    logger.addHandler(file_handler)

    # Solo mostrar en terminal si verbose=True
    if verbose:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] %(message)s'))
        logger.addHandler(console_handler)


# ===============================
#   PARSER DE LOGS
# ===============================
def extract_metrics_from_log(log_path):
    with open(log_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    finals = {"ISMCTS": None, "Greedy": None, "Random": None}
    states = {}

    for idx, line in enumerate(lines):
        if "Final ISMCTS" in line:
            finals["ISMCTS"] = (line, idx)
        if "Final Greedy" in line:
            finals["Greedy"] = (line, idx)
        if "Final Random" in line:
            finals["Random"] = (line, idx)

        if "State updated" in line:
            m = re.search(r"State updated\s+([A-Za-z0-9_]+)", line)
            if m:
                algo = m.group(1)
                states.setdefault(algo, []).append((line, idx))

    def parse_final_line(line):
        match = re.search(
            r"robots finished\s*=\s*(\d+).*?robots exhausted\s*=\s*(\d+).*?"
            r"tasks completed\s*=\s*(\d+).*?tasks expired\s*=\s*(\d+)",
            line,
            flags=re.IGNORECASE,
        )
        if match:
            return {
                "surviving_robots": int(match.group(1)),
                "exausted_robots": int(match.group(2)),
                "completed_tasks": int(match.group(3)),
                "expired_tasks": int(match.group(4)),
            }
        return None

    def get_last_time_before_final(algo, final_idx):
        for line, idx in reversed(states.get(algo, [])):
            if idx < final_idx:
                m_time = re.search(r"Time:\s*([\d\.]+)", line)
                if m_time:
                    return float(m_time.group(1))
        return ""

    metrics = {}
    for algo in ["ISMCTS", "Greedy", "Random"]:
        metrics[algo] = {
            "surviving_robots": "",
            "exausted_robots": "",
            "completed_tasks": "",
            "expired_tasks": "",
            "simulated_time": "",
            "unassigned_tasks": "",
        }
        if finals.get(algo):
            parsed = parse_final_line(finals[algo][0])
            if parsed:
                metrics[algo].update(parsed)
            sim_time = get_last_time_before_final(algo, finals[algo][1])
            metrics[algo]["simulated_time"] = sim_time

        if (
            metrics[algo]["completed_tasks"] != ""
            and metrics[algo]["expired_tasks"] != ""
        ):
            metrics[algo]["unassigned_tasks"] = 0

    return metrics


# ===============================
#   CORE DE EXPERIMENTOS
# ===============================
def clean_experiment_folder(experiment_folder):
    logging.shutdown()
    if os.path.exists(experiment_folder):
        shutil.rmtree(experiment_folder)
    os.makedirs(experiment_folder, exist_ok=True)


def copy_state_if_possible(state):
    try:
        return state.clone()
    except Exception:
        import copy as _copy

        return _copy.deepcopy(state)


def run_batch_experiments(
    num_robots,
    num_tasks,
    task_difficulty,
    num_experiments,
    experiment_folder,
    overwrite_excel=False,
    verbose=True,
):
    if overwrite_excel:
        clean_experiment_folder(experiment_folder)

    excel_path = os.path.join(experiment_folder, "experiments_results.xlsx")
    if not overwrite_excel and os.path.exists(excel_path):
        df_results = pd.read_excel(excel_path)
    else:
        df_results = pd.DataFrame(
            columns=[
                "experiment_id",
                "algorithm",
                "num_robots",
                "num_tasks",
                "task_difficulty",
                "completed_tasks",
                "expired_tasks",
                "surviving_robots",
                "exausted_robots",
                "simulated_time",
                "unassigned_tasks",
                "real_execution_time",
            ]
        )

    batch_rows = []

    for i in range(num_experiments):
        experiment_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{i}"
        setup_logger(experiment_id, experiment_folder,verbose)

        world = World(
            num_robots=num_robots,
            num_tasks=num_tasks,
            num_stations=2,
            grid_size=10,
            task_costs=task_difficulty,
        )
        tasks = world.get_all_tasks()
        robots = world.get_all_agents()

        state = State(id=0, time=0, step=1, robots=robots, tasks=tasks)
        state_greedy = copy_state_if_possible(state)
        world_greedy = world.clone()
        state_random = copy_state_if_possible(state)
        world_random = world.clone()

        real_times = {}

        t0 = time.time()
        Simulation_ISMCTS().sim(state, world, first=True)
        real_times["ISMCTS"] = time.time() - t0

        t0 = time.time()
        Simulation_Greedy().sim(state_greedy, world_greedy)
        real_times["Greedy"] = time.time() - t0

        t0 = time.time()
        Simulation_Random().sim(state_random, world_random)
        real_times["Random"] = time.time() - t0

        logger = logging.getLogger()
        for handler in logger.handlers:
            handler.flush()

        log_path = os.path.join(experiment_folder, f"experiment_{experiment_id}.log")
        all_metrics = extract_metrics_from_log(log_path)

        for algo in ["ISMCTS", "Greedy", "Random"]:
            m = all_metrics.get(algo, {})
            completed = m.get("completed_tasks", 0)
            expired = m.get("expired_tasks", 0)

            unassigned = num_tasks - completed - expired

            row = [
                experiment_id,
                algo,
                num_robots,
                num_tasks,
                task_difficulty,
                completed,
                expired,
                m.get("surviving_robots", ""),
                m.get("exausted_robots", ""),
                m.get("simulated_time", ""),
                unassigned,
                real_times.get(algo, ""),
            ]
            df_results.loc[len(df_results)] = row
            batch_rows.append(row)

        time.sleep(0.5)

    # Medias y desviaciones
    batch_df = pd.DataFrame(batch_rows, columns=df_results.columns)
    for algo in ["ISMCTS", "Greedy", "Random"]:
        algo_df = batch_df[batch_df["algorithm"] == algo]
        if not algo_df.empty:
            mean_values = algo_df.mean(numeric_only=True)
            std_values = algo_df.std(numeric_only=True)

            df_results.loc[len(df_results)] = [
                f"mean_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                algo,
                num_robots,
                num_tasks,
                task_difficulty,
                mean_values.get("completed_tasks", ""),
                mean_values.get("expired_tasks", ""),
                mean_values.get("surviving_robots", ""),
                mean_values.get("exausted_robots", ""),
                mean_values.get("simulated_time", ""),
                mean_values.get("unassigned_tasks", ""),
                mean_values.get("real_execution_time", ""),
            ]

            df_results.loc[len(df_results)] = [
                f"std_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                algo,
                num_robots,
                num_tasks,
                task_difficulty,
                std_values.get("completed_tasks", ""),
                std_values.get("expired_tasks", ""),
                std_values.get("surviving_robots", ""),
                std_values.get("exausted_robots", ""),
                std_values.get("simulated_time", ""),
                std_values.get("unassigned_tasks", ""),
                std_values.get("real_execution_time", ""),
            ]

    df_results.to_excel(excel_path, index=False)


# ===============================
#   RUNNERS UNIFICADOS
# ===============================
def run_experiments_range(
    experiment_name,
    mode,  # "difficulty" | "tasks" | "robots"
    min_value,
    max_value,
    step,
    num_repetitions,
    fixed_robots=5,
    fixed_tasks=30,
    fixed_difficulty=6,
    overwrite_excel=False,
    verbose=True,
):
    """
    Ejecuta experimentos variando un parámetro (dificultad, tareas o robots).
    """
    experiment_folder = os.path.join("experiments", experiment_name)
    os.makedirs(experiment_folder, exist_ok=True)

    current_value = min_value
    while current_value <= max_value + 1e-9:
        print(f"\n>>> Ejecutando {mode} = {current_value} <<<")

        if mode == "difficulty":
            run_batch_experiments(
                num_robots=fixed_robots,
                num_tasks=fixed_tasks,
                task_difficulty=current_value,
                num_experiments=num_repetitions,
                experiment_folder=experiment_folder,
                overwrite_excel=overwrite_excel,
                verbose=verbose,
            )

        elif mode == "tasks":
            run_batch_experiments(
                num_robots=fixed_robots,
                num_tasks=int(current_value),
                task_difficulty=fixed_difficulty,
                num_experiments=num_repetitions,
                experiment_folder=experiment_folder,
                overwrite_excel=overwrite_excel,
                verbose=verbose,
            )

        elif mode == "robots":
            run_batch_experiments(
                num_robots=int(current_value),
                num_tasks=fixed_tasks,
                task_difficulty=fixed_difficulty,
                num_experiments=num_repetitions,
                experiment_folder=experiment_folder,
                overwrite_excel=overwrite_excel,
                verbose=verbose,
            )

        overwrite_excel = False
        current_value += step


# ===============================
#   MAIN
# ===============================
if __name__ == "__main__":
    # ejemplo: variar numero de tareas
    run_experiments_range(
        experiment_name="experiments_task_num",
        mode="tasks",
        min_value=10,
        max_value=100,
        step=5,
        num_repetitions=30,
        fixed_robots=5,
        fixed_difficulty=6,
        overwrite_excel=True,
        verbose=False,
    )
