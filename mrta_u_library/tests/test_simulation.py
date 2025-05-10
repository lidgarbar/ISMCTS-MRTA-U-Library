import time
import logging
import sys

from mrta_u_library.src.core.world import World
from mrta_u_library.src.environment.simulation import Simulation
from mrta_u_library.src.core.state import State

# Logging
logger = logging.getLogger()
logger.setLevel(logging.DEBUG)

if logger.hasHandlers():
    logger.handlers.clear()

console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.DEBUG)
console_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] %(message)s'))
logger.addHandler(console_handler)

# Crear el mundo y obtener sus elementos
world = World()
tasks = world.get_all_tasks()
robots = world.get_all_agents()
stations = world.get_all_stations()

[robot.print() for robot in robots]
[t.print() for t in tasks]
print("Tiempo actual:", world.get_time())

# Crear estado inicial
state = State(id= 0, time=100, step=1,robots=robots, tasks=tasks)
# Ejecutar la simulación IS-MCTS
sim = Simulation()
sim.sim(state, world, first=True)
