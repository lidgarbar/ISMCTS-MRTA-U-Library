# plot_results_all.py
import os
import pandas as pd
import matplotlib.pyplot as plt

BASE_EXPERIMENT_FOLDER = "experiments"
TASK_NUM_FOLDER = os.path.join(BASE_EXPERIMENT_FOLDER, "experiments_task_num")
ROBOT_NUM_FOLDER = os.path.join(BASE_EXPERIMENT_FOLDER, "experiments_robot_num")
DIFFICULTY_FOLDER = os.path.join(BASE_EXPERIMENT_FOLDER, "experiments_task_dif")


def generate_plots(folder, varying_param, show_plots=False, std_factor=1.0):
    excel_path = os.path.join(folder, "experiments_results.xlsx")
    plots_folder = os.path.join(folder, "plots")
    os.makedirs(plots_folder, exist_ok=True)

    # Leer resultados
    df = pd.read_excel(excel_path)

    # Solo medias y desviaciones típicas
    df_mean = df[df["experiment_id"].str.startswith("mean_")]
    df_std  = df[df["experiment_id"].str.startswith("std_")]

    # Parámetros a fijar = todos menos el que varía
    all_params = ["num_tasks", "num_robots", "task_difficulty"]
    fixed_params = [p for p in all_params if p != varying_param]

    # Escenarios posibles con los parámetros fijos
    scenarios = df_mean[fixed_params].drop_duplicates()

    # Métricas a representar
    metrics = {
        "completed_tasks": "Tareas completadas",
        "expired_tasks": "Tareas caducadas",
        "surviving_robots": "Robots supervivientes",
        "real_execution_time": "Tiempo real",
        "simulated_time": "Tiempo simulado"
    }

    for _, scenario in scenarios.iterrows():
        # Filtrar el escenario en mean y std por separado
        cond_mean = True
        cond_std  = True
        for p in fixed_params:
            cond_mean &= (df_mean[p] == scenario[p])
            cond_std  &= (df_std[p] == scenario[p])

        subset_mean = df_mean[cond_mean]
        subset_std  = df_std[cond_std]

        

        for metric, ylabel in metrics.items():


            plt.figure(figsize=(8,5))
            for algo in subset_mean["algorithm"].unique():
                mean_algo = subset_mean[subset_mean["algorithm"] == algo]
                std_algo  = subset_std[subset_std["algorithm"] == algo]

                plt.errorbar(
                    mean_algo[varying_param],
                    mean_algo[metric],
                    yerr=std_factor * std_algo[metric],
                    marker="o",
                    capsize=4,
                    label=algo
                )

            title = f"{ylabel} vs {varying_param}\n" + ", ".join([f"{p}={scenario[p]}" for p in fixed_params])
            plt.title(title)
            plt.xlabel(varying_param)
            plt.ylabel(f"{ylabel} (media ± {std_factor}·std)")
            plt.legend()
            plt.grid(True, linestyle="--", alpha=0.6)
            plt.tight_layout()

            # Guardar imagen
            filename = f"{metric}_vs_{varying_param}_" + "_".join([f"{p}{scenario[p]}" for p in fixed_params]) + ".png"
            plt.savefig(os.path.join(plots_folder, filename))

            if show_plots:
                plt.show()
            plt.close()

    print(f"Gráficas generadas en '{plots_folder}' ({varying_param})")



def plot_all(show_plots=False, std_factor=1.0):
    print("== Generando plots por dificultad de tarea ==")
    generate_plots(DIFFICULTY_FOLDER, varying_param="task_difficulty", show_plots=show_plots, std_factor=std_factor)

    print("== Generando plots por número de tareas ==")
    generate_plots(TASK_NUM_FOLDER, varying_param="num_tasks", show_plots=show_plots, std_factor=std_factor)

    print("== Generando plots por número de robots ==")
    generate_plots(ROBOT_NUM_FOLDER, varying_param="num_robots", show_plots=show_plots, std_factor=std_factor)



if __name__ == "__main__":
    plot_all(show_plots=False, std_factor=0.35)
