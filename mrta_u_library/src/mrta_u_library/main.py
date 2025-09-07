import argparse
from .algorithms.run_experiments import run_batch_experiments


def main():
    parser = argparse.ArgumentParser(description="MRTA+U Library Runner")
    parser.add_argument("--robots", type=int, default=5, help="Number of robots")
    parser.add_argument("--tasks", type=int, default=30, help="Number of tasks")
    parser.add_argument("--difficulty", type=float, default=5.0, help="Task difficulty factor")
    parser.add_argument("--runs", type=int, default=3, help="Number of runs per experiment")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing Excel file")

    args = parser.parse_args()

    run_batch_experiments(
        num_robots=args.robots,
        num_tasks=args.tasks,
        task_difficulty=args.difficulty,
        num_experiments=args.runs,
        overwrite_excel=args.overwrite
    )


if __name__ == "__main__":
    main()
