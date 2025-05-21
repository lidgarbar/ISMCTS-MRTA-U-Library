import time
import logging
import sys
from mrta_u_library.src.core.world import World
from mrta_u_library.src.environment.simulation import Simulation
from mrta_u_library.src.core.state import State
from mrta_u_library.src.algorithms.greedy import Simulation_Greedy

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
state_greedy= state.clone()
world_greedy= world.clone()
# Ejecutar la simulación IS-MCTS
# TODO: Meter mas metricas
def test_sim():
    sim = Simulation()
    sim.sim(state, world, first=True)
    #sim_greedy = Simulation_Greedy()
    #sim_greedy.sim(state_greedy,world_greedy)

# TODO: Hacer una tabla con diferentes pruebas cambiando unicamente un param (por ej: dif tarea, num_rbots) para estudira
# como afecta ese param a la ejecucion y probar con K1 y K2 del reward desde el 0,1 
world_complicado=  World(num_robots=5, num_tasks=30,num_stations=2,grid_size=10,task_costs=3)

tasks_complicado = world_complicado.get_all_tasks()
robots_complicado = world_complicado.get_all_agents()
state_complicado = State(id=0, time=0, step=1, robots=robots_complicado, tasks=tasks_complicado)

state_complicado_greedy= state_complicado.clone()
world_complicado_greedy= world_complicado.clone()
def test_complicado():
    sim_complicado = Simulation()
    sim_complicado.sim(state_complicado,world_complicado,first=True)
    #sim_greedy = Simulation_Greedy()
    #sim_greedy.sim(state_complicado_greedy,world_complicado_greedy)