import logging
import sys
from ..core.world import World
from ..algorithms.ismcts import Simulation_ISMCTS
from ..core.state import State
from ..algorithms.greedy import Simulation_Greedy
from ..algorithms.random import Simulation_Random


# Configuración de logging centralizada
logger = logging.getLogger()
logger.setLevel(logging.DEBUG)

if logger.hasHandlers():
    logger.handlers.clear()

# Mostrar en consola
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.DEBUG)
console_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] %(message)s'))
logger.addHandler(console_handler)

# Guardar en archivo
file_handler = logging.FileHandler("simulation.log", mode='w')
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] %(message)s'))
logger.addHandler(file_handler)

# Crear el mundo y obtener sus elementos
world = World()
tasks = world.get_all_tasks()
robots = world.get_all_agents()
stations = world.get_all_stations()

[robot.print() for robot in robots]
[t.print() for t in tasks]
print("Tiempo actual:", world.get_time())

# Crear estado inicial
state = State(id=0, time=0, step=1, robots=robots, tasks=tasks)
state_greedy = state.clone()
world_greedy = world.clone()
state_random = state.clone()
world_random = world.clone()
state_indiv = state.clone()
world_indiv = world.clone()

def test_sim():
    
    sim = Simulation_ISMCTS()
    sim.sim(state, world, first=True)

    

    sim_greedy = Simulation_Greedy()
    sim_greedy.sim(state_greedy, world_greedy)
    
    sim_random = Simulation_Random()
    sim_random.sim(state_random, world_random)
    
    
    

# Escenario complicado para pruebas
world_complicado = World(num_robots=5, num_tasks=30, num_stations=2, grid_size=10, task_costs=5)
tasks_complicado = world_complicado.get_all_tasks()
robots_complicado = world_complicado.get_all_agents()
state_complicado = State(id=0, time=0, step=1, robots=robots_complicado, tasks=tasks_complicado)

state_complicado_greedy = state_complicado.clone()
world_complicado_greedy = world_complicado.clone()

state_complicado_random = state_complicado.clone()
world_complicado_random = world_complicado.clone()

state_complicado_indiv = state_complicado.clone()
world_complicado_indiv = world_complicado.clone()

def test_complicado():
    
    
    sim_complicado_corregido = Simulation_ISMCTS()
    sim_complicado_corregido.sim(state_complicado, world_complicado, first=True)

    
    
    sim_greedy = Simulation_Greedy()
    sim_greedy.sim(state_complicado_greedy, world_complicado_greedy)
    sim_random = Simulation_Random()
    sim_random.sim(state_complicado_random, world_complicado_random)