import pytest
import sys
import os


# Ahora ya puedes importar como si estuvieras dentro de src
from mrta_u_library.src.core.robot import Robot
from mrta_u_library.src.core.task import Task
from mrta_u_library.src.core.station import Station

# Fixtures para tareas y estaciones
@pytest.fixture
def example_task():
    return Task(
        id=1,
        position=(5, 5),
        difficulty=1.0,
        num_robots=1,
        completion_function=None,
        time_deadline=10
    )

@pytest.fixture
def completed_task():
    task= Task(
        id=2,
        position=(3, 3),
        difficulty=1.0,
        num_robots=1,
        completion_function=None,
        time_deadline=15
    )
    task.state = 'completed'
    task.time_assigned = 5
    return task

@pytest.fixture
def failed_task():
    task = Task(
        id=3,
        position=(2, 2),
        difficulty=1.0,
        num_robots=1,
        completion_function=None,
        time_deadline=10
    )
    task.state = 'failed'
    task.time_assigned = 5
    return task

@pytest.fixture
def mock_station(monkeypatch):
    class MockStation:
        def __init__(self):
            self.position = (0, 0)
            self.calls = 0
        def recharge(self, robot):
            self.calls += 1
            return self.calls % 2 == 0  # A veces recarga, a veces no
    return MockStation()


# Test: inicialización básica
def test_robot_initialization():
    robot = Robot(id=1, position=(0, 0), speed=1.0, battery=100.0)
    assert robot.id == 1
    assert robot.position == (0, 0)
    assert robot.speed == 1.0
    assert robot.state == 'available'
    assert robot.battery == 100.0
    assert robot.task is None  # Al principio no tiene tarea asignada
    assert robot.station is None

# Test: movimiento hacia la tarea
def test_robot_moves_towards_task(example_task):
    robot = Robot(id=1, position=(0.0, 0.0), speed=1.0, battery=100.0)
    robot.task = example_task
    robot.station = None
    original_position = robot.position
    robot.move_towards_task()
    assert robot.position != original_position  # Debería haberse movido

# Test: no se mueve si no hay tarea o está asignado a una estación
def test_robot_does_not_move_without_task():
    robot = Robot(id=1, position=(0.0, 0.0), speed=1.0, battery=100.0)
    robot.task = None
    robot.move_towards_task()
    assert robot.position == (0.0, 0.0)

# Test: has_completed_task devuelve True cuando la tarea se completa
def test_robot_has_completed_task(completed_task):
    robot = Robot(id=1, position=(0.0, 0.0), speed=1.0, battery=100.0)
    robot.task = completed_task
    assert robot.has_completed_task()

# Test: finish_task limpia los datos si la tarea fue completada
def test_robot_finish_task_resets_state(completed_task):
    robot = Robot(id=1, position=(0.0, 0.0), speed=1.0, battery=100.0)
    robot.task = completed_task
    robot.finish_task()
    assert robot.task is None
    assert robot.state == 'available'

# Test: finish_task si falla la tarea
def test_robot_finish_task_failed(failed_task):
    robot = Robot(id=1, position=(0.0, 0.0), speed=1.0, battery=100.0)
    robot.task = failed_task
    robot.finish_task()
    assert robot.task is None
    assert robot.state == 'available'

# Test: is_busy
def test_robot_is_busy():
    robot = Robot(id=1, position=(0.0, 0.0), speed=1.0, battery=100.0)
    robot.state = 'busy'
    assert robot.is_busy()

# Test: next_time_available en distintos estados
def test_next_time_available_logic(mock_station):
    robot = Robot(id=1, position=(0.0, 0.0), speed=1.0, battery=100.0)
    
    # Estado 'busy'
    robot.state = 'busy'
    assert robot.next_time_available() == float('inf')
    
    # Estado 'recharging' y recarga no disponible
    robot.state = 'recharging'
    robot.station = mock_station
    assert robot.next_time_available() == 0
    assert robot.state == 'available'
    
    # Estado 'recharging' y recarga exitosa
    robot.state = 'recharging'
    robot.station = mock_station
    assert robot.next_time_available() == float('inf')
    
    # Estado 'available'
    robot.state = 'available'
    assert robot.next_time_available() == 0

# Test: estado desconocido lanza excepción
def test_next_time_available_raises():
    robot = Robot(id=1, position=(0.0, 0.0), speed=1.0, battery=100.0)
    robot.state = 'flhda'
    with pytest.raises(ValueError):
        robot.next_time_available()
