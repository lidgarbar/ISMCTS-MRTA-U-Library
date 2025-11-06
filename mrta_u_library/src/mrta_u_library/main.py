import argparse
from .experiments.run_experiments import run_batch_experiments
from .experiments.run_experiments_range import run_experiments_range
from .experiments.plots import plot_all  

def main():
    parser = argparse.ArgumentParser(description="MRTA+U Library Runner")

    subparsers = parser.add_subparsers(dest="command", required=True)

    # --------------------
    # Subcomando: batch
    # --------------------
    batch_parser = subparsers.add_parser("batch", help="Ejecutar un único conjunto de experimentos")
    batch_parser.add_argument("--robots", type=int, default=5, help="Number of robots")
    batch_parser.add_argument("--tasks", type=int, default=30, help="Number of tasks")
    batch_parser.add_argument("--difficulty", type=float, default=5.0, help="Task difficulty factor")
    batch_parser.add_argument("--runs", type=int, default=3, help="Number of runs per experiment")
    batch_parser.add_argument("--overwrite", action="store_true", help="Overwrite existing Excel file")
    batch_parser.add_argument("--verbose", action="store_true", help="Show logs in console")

    # --------------------
    # Subcomando: range
    # --------------------
    range_parser = subparsers.add_parser("range", help="Ejecutar experimentos variando un parámetro")
    range_parser.add_argument("mode", choices=["difficulty", "tasks", "robots"], help="Parameter to vary")
    range_parser.add_argument("--min", type=float, required=True, help="Minimum value of the parameter")
    range_parser.add_argument("--max", type=float, required=True, help="Maximum value of the parameter")
    range_parser.add_argument("--step", type=float, required=True, help="Step size for the parameter")
    range_parser.add_argument("--runs", type=int, default=3, help="Number of runs per value")
    range_parser.add_argument("--robots", type=int, default=5, help="Fixed number of robots (when not varying)")
    range_parser.add_argument("--tasks", type=int, default=30, help="Fixed number of tasks (when not varying)")
    range_parser.add_argument("--difficulty", type=float, default=5.0, help="Fixed task difficulty (when not varying)")
    range_parser.add_argument("--overwrite", action="store_true", help="Overwrite existing Excel file")
    range_parser.add_argument("--verbose", action="store_true", help="Show logs in console")
    range_parser.add_argument("--name", type=str, default="experiments_range", help="Name of experiment folder")

    # --------------------
    # Subcomando: plot
    # --------------------
    plot_parser = subparsers.add_parser("plot", help="Generar gráficas a partir de resultados existentes")
    plot_parser.add_argument("--show", action="store_true", help="Mostrar gráficos en pantalla además de guardarlos")
    plot_parser.add_argument("--std-factor", type=float, default=0.35, help="Factor multiplicador para la desviación típica en las barras de error")

    args = parser.parse_args()

    if args.command == "batch":
        run_batch_experiments(
            num_robots=args.robots,
            num_tasks=args.tasks,
            task_difficulty=args.difficulty,
            num_experiments=args.runs,
            experiment_folder="experiments/experiments_batch",
            overwrite_excel=args.overwrite,
            verbose=args.verbose,
        )

    elif args.command == "range":
        run_experiments_range(
            experiment_name=args.name,
            mode=args.mode,
            min_value=args.min,
            max_value=args.max,
            step=args.step,
            num_repetitions=args.runs,
            fixed_robots=args.robots,
            fixed_tasks=args.tasks,
            fixed_difficulty=args.difficulty,
            overwrite_excel=args.overwrite,
            verbose=args.verbose,
        )

    elif args.command == "plot":
        plot_all(show_plots=args.show, std_factor=args.std_factor)


if __name__ == "__main__":
    main()

