import pytest
from mrta_u_library.src.algorithms.run_experiments import run_batch_experiments

@pytest.mark.parametrize("num_robots,num_tasks,task_difficulty,num_experiments", [
    (3, 10, 3, 1),
    (4, 20, 4, 1),
])
def test_batch_runs_without_error(num_robots, num_tasks, task_difficulty, num_experiments):
    run_batch_experiments(num_robots, num_tasks, task_difficulty, num_experiments)
    assert True  # Mínima aserción para que pytest lo considere test válido
