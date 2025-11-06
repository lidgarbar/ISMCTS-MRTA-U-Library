import os
import csv
import logging
import sys
from datetime import datetime
import re
import time
import pandas as pd
import shutil

from ..core.world import World
from ..core.state import State
from ..algorithms.ismcts import Simulation_ISMCTS
from ..algorithms.greedy import Simulation_Greedy
from ..algorithms.random import Simulation_Random

EXPERIMENT_FOLDER = "experiments"
os.makedirs(EXPERIMENT_FOLDER, exist_ok=True)


def setup_logger(experiment_id):
    """
    Inicializa logger global para volcar a archivo y consola.
    Arreglado el formato de consola (había un paréntesis extra).
    """
    log_file = os.path.join(EXPERIMENT_FOLDER, f"experiment_{experiment_id}.log")

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # limpiamos handlers previos
    for h in list(logger.handlers):
        logger.removeHandler(h)

    file_handler = logging.FileHandler(log_file, mode='w', encoding='utf-8')
    file_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] %(message)s'))
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] %(message)s'))
    logger.addHandler(console_handler)

def extract_metrics_from_log(log_path):
    with open(log_path, "r", encoding='utf-8') as f:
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
            line, flags=re.IGNORECASE
        )
        if match:
            return {
                "surviving_robots": int(match.group(1)),
                "exausted_robots": int(match.group(2)),
                "completed_tasks": int(match.group(3)),
                "expired_tasks": int(match.group(4))
            }
        return None

    def get_last_time_before_final(algo, final_idx):
        """Devuelve el Time del último Estado actualizado antes de la línea Final."""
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
            "simulated_time": "",   # ahora es el time simulado, no el Step
            "unassigned_tasks": ""
        }
        if finals.get(algo):
            parsed = parse_final_line(finals[algo][0])
            if parsed:
                metrics[algo].update(parsed)
            sim_time = get_last_time_before_final(algo, finals[algo][1])
            metrics[algo]["simulated_time"] = sim_time

        if metrics[algo]["completed_tasks"] != "" and metrics[algo]["expired_tasks"] != "":
            tt = metrics[algo]["completed_tasks"] + metrics[algo]["expired_tasks"]
            metrics[algo]["unassigned_tasks"] = 0  # ya no calculamos con total_tasks

    return metrics


def clean_experiment_folder():
    """
    Elimina archivos dentro de la carpeta EXPERIMENT_FOLDER.
    """
    logging.shutdown()  # Cierra todos los logs abiertos

    if os.path.exists(EXPERIMENT_FOLDER):
        for filename in os.listdir(EXPERIMENT_FOLDER):
            file_path = os.path.join(EXPERIMENT_FOLDER, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.remove(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                print(f"No se pudo eliminar {file_path}: {e}")

def run_batch_experiments(num_robots, num_tasks, task_difficulty, num_experiments, overwrite_excel=False):
    if overwrite_excel:
        clean_experiment_folder()

    excel_path = os.path.join(EXPERIMENT_FOLDER, "experiments_results.xlsx")
    if not overwrite_excel and os.path.exists(excel_path):
        df_results = pd.read_excel(excel_path)
    else:
        df_results = pd.DataFrame(columns=[
            "experiment_id", "algorithm", "num_robots", "num_tasks", "task_difficulty",
            "completed_tasks", "expired_tasks", "surviving_robots", "exausted_robots",
            "simulated_time", "unassigned_tasks", "real_execution_time"
        ])

    batch_rows = []  # 🔹 guardamos resultados del batch actual

    for i in range(num_experiments):
        experiment_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{i}"
        setup_logger(experiment_id)

        world = World(num_robots=num_robots, num_tasks=num_tasks, num_stations=2,
                      grid_size=10, task_costs=task_difficulty)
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

        log_path = os.path.join(EXPERIMENT_FOLDER, f"experiment_{experiment_id}.log")
        all_metrics = extract_metrics_from_log(log_path)

        for algo in ["ISMCTS", "Greedy", "Random"]:
            m = all_metrics.get(algo, {})
            completed = m.get("completed_tasks", 0)
            expired = m.get("expired_tasks", 0)

            # 🔹 Recalcular unassigned correctamente
            unassigned = num_tasks - completed - expired

            row = [
                experiment_id, algo, num_robots, num_tasks, task_difficulty,
                completed, expired,
                m.get("surviving_robots", ""),
                m.get("exausted_robots", ""),
                m.get("simulated_time", ""),
                unassigned,
                real_times.get(algo, "")
            ]
            df_results.loc[len(df_results)] = row
            batch_rows.append(row)

        time.sleep(0.5)

    # Calcular medias y desviaciones del batch por algoritmo
    batch_df = pd.DataFrame(batch_rows, columns=df_results.columns)
    for algo in ["ISMCTS", "Greedy", "Random"]:
        algo_df = batch_df[batch_df["algorithm"] == algo]
        if not algo_df.empty:
            mean_values = algo_df.mean(numeric_only=True)
            std_values = algo_df.std(numeric_only=True)

            # 🔹 Recalcular unassigned en la media
            unassigned_mean = num_tasks - mean_values.get("completed_tasks", 0) - mean_values.get("expired_tasks", 0)
            unassigned_std = std_values.get("unassigned_tasks", 0)

            # Guardar fila con medias
            df_results.loc[len(df_results)] = [
                f"mean_{datetime.now().strftime('%Y%m%d_%H%M%S')}", algo,
                num_robots, num_tasks, task_difficulty,
                mean_values.get("completed_tasks", ""),
                mean_values.get("expired_tasks", ""),
                mean_values.get("surviving_robots", ""),
                mean_values.get("exausted_robots", ""),
                mean_values.get("simulated_time", ""),
                unassigned_mean,
                mean_values.get("real_execution_time", "")
            ]

            # Guardar fila con desviaciones típicas
            df_results.loc[len(df_results)] = [
                f"std_{datetime.now().strftime('%Y%m%d_%H%M%S')}", algo,
                num_robots, num_tasks, task_difficulty,
                std_values.get("completed_tasks", ""),
                std_values.get("expired_tasks", ""),
                std_values.get("surviving_robots", ""),
                std_values.get("exausted_robots", ""),
                std_values.get("simulated_time", ""),
                unassigned_std,
                std_values.get("real_execution_time", "")
            ]


    df_results.to_excel(excel_path, index=False)



def copy_state_if_possible(state):
    """
    Intentamos clonar el state si tiene .clone(); si no, hacemos deepcopy.
    """
    try:
        return state.clone()
    except Exception:
        import copy as _copy
        return _copy.deepcopy(state)


if __name__ == "__main__":
    # ejemplo de uso: lanzar 3 experimentos con 5 robots y 30 tareas y dificultad 5, 10 y 15
    #run_batch_experiments(5, 30, 5, 3, True)
    #run_batch_experiments(5, 30, 10, 3)
    #run_batch_experiments(5, 30, 15, 3)
    # 3 experimentos con 10 robots con 40 y 50 tareas de dificultad 15
    run_batch_experiments(10, 40, 15, 3)
    run_batch_experiments(10, 50, 15, 3)