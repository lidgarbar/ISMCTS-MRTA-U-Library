import pytest
from ..algorithms.run_experiments import run_batch_experiments

@pytest.mark.parametrize("num_robots,num_tasks,task_difficulty,num_experiments", [
    (3, 10, 3, 1),
    (4, 20, 4, 1),
])
def test_batch_runs_without_error(num_robots, num_tasks, task_difficulty, num_experiments):
    """
    Basic smoke test: ensure run_batch_experiments runs without raising an exception
    for small experiments. This test does not validate correctness of outputs, only
    that the function completes successfully.
    """
    # We pass overwrite_excel=True to avoid reading/writing previous experiment excel files
    run_batch_experiments(num_robots, num_tasks, task_difficulty, num_experiments, overwrite_excel=True)
    assert True  # Minimal assertion so pytest treats this as a valid test
