import os
import csv
import logging
import sys
from datetime import datetime
import re
import time


from mrta_u_library.src.core.world import World
from mrta_u_library.src.core.state import State
from mrta_u_library.src.algorithms.ismcts import Simulation_ISMCTS
from mrta_u_library.src.algorithms.greedy import Simulation_Greedy
from mrta_u_library.src.algorithms.random import Simulation_Random

EXPERIMENT_FOLDER = "experiments"
os.makedirs(EXPERIMENT_FOLDER, exist_ok=True)

def setup_logger(experiment_id):
    log_file = os.path.join(EXPERIMENT_FOLDER, f"experiment_{experiment_id}.log")

    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()

    file_handler = logging.FileHandler(log_file, mode='w')
    file_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] %(message)s'))
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter('%(asctime)s) [%(levelname)s] %(message)s'))
    logger.addHandler(console_handler)

def extract_metrics_from_log(log_path):
    with open(log_path, "r") as f:
        lines = f.readlines()

    metrics = {}
    for line in reversed(lines):
        if "Final ISMCTS" in line:
            metrics["ISMCTS"] = extract(line)
        elif "Final Greedy" in line:
            metrics["Greedy"] = extract(line)
        elif "Fin de simulacion Random" in line:
            metrics["Random"] = extract(line)
        if len(metrics) == 3:
            break
    return metrics

def extract(line):
    match = re.search(
        r"robots finalizados\s*=\s*(\d+)\s+y\s+robots exaustos\s*=\s*(\d+).*"
        r"tareas completadas\s*=\s*(\d+)\s+y\s+tareas caducadas\s*=\s*(\d+)",
        line
    )
    if not match:
        return {
            "completed_tasks": "",
            "expired_tasks": "",
            "surviving_robots": "",
            "exausted_robots": "",
            "total_time": ""
        }

    return {
        "surviving_robots": int(match.group(1)),
        "exausted_robots": int(match.group(2)),
        "completed_tasks": int(match.group(3)),
        "expired_tasks": int(match.group(4)),
        "total_time": 0
    }


def clean_experiment_folder():
    logging.shutdown()  # Cierra todos los logs abiertos

    for filename in os.listdir(EXPERIMENT_FOLDER):
        file_path = os.path.join(EXPERIMENT_FOLDER, filename)
        if os.path.isfile(file_path):
            try:
                os.remove(file_path)
            except PermissionError as e:
                print(f"No se pudo eliminar {file_path}: {e}")

def run_batch_experiments(num_robots, num_tasks, task_difficulty, num_experiments):
    clean_experiment_folder()

    csv_path = os.path.join(EXPERIMENT_FOLDER, "experiments_results.csv")
    with open(csv_path, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow([
            "experiment_id", "algorithm", "num_robots", "num_tasks", "task_difficulty",
            "completed_tasks", "expired_tasks", "surviving_robots", "exausted_robots", "total_time"
        ])

        for i in range(num_experiments):
            experiment_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{i}"
            setup_logger(experiment_id)

            world = World(num_robots=num_robots, num_tasks=num_tasks, num_stations=2,
                          grid_size=10, task_costs=task_difficulty)
            tasks = world.get_all_tasks()
            robots = world.get_all_agents()

            state = State(id=0, time=0, step=1, robots=robots, tasks=tasks)
            state_greedy = state.clone()
            world_greedy = world.clone()
            state_random = state.clone()
            world_random = world.clone()

            Simulation_ISMCTS().sim(state, world, first=True)
            Simulation_Greedy().sim(state_greedy, world_greedy)
            Simulation_Random().sim(state_random, world_random)

            logger = logging.getLogger()
            for handler in logger.handlers:
                handler.flush()
            logging.shutdown()  # CIERRA handlers para liberar archivos

            log_path = os.path.join(EXPERIMENT_FOLDER, f"experiment_{experiment_id}.log")
            all_metrics = extract_metrics_from_log(log_path)

            for algo in ["ISMCTS", "Greedy", "Random"]:
                m = all_metrics.get(algo, {})
                writer.writerow([
                    experiment_id, algo, num_robots, num_tasks, task_difficulty,
                    m.get("completed_tasks", ""), m.get("expired_tasks", ""),
                    m.get("surviving_robots", ""), m.get("exausted_robots", ""),
                    m.get("total_time", "")
                ])

            time.sleep(0.5)  # pausar medio segundo para evitar conflictos en Windows
