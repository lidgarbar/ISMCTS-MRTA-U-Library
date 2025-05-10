import random
import time

# Ahora ya puedes importar como si estuvieras dentro de src
from mrta_u_library.src.core.world import World


# Crear una instancia del mundo con parámetros por defecto
world = World()

tasks =  world.get_all_tasks()
robots =  world.get_all_agents()
stations = world.get_all_stations()
# Puedes imprimir algunas propiedades para verificar que se ha instanciado correctamente
print("Robots:", [robot.print() for robot in robots])
print("Tareas:", [t.print() for t in tasks])
print("Tiempo actual:", world.get_time())


# Asignamos tareas a robots (si no están ocupados)
for task in tasks:
    for robot in robots:
        if not robot.is_busy() and len(task.assigned_robots) < task.num_robots:
            robot.task = task
            task.assigned_robots.append(robot)

# Función para ejecutar una simulación simple
def run_simulation(robots, stations, tasks):
    simulation_time = 0.0  # Tiempo en la simulación
    max_time = 20.0
    time_step = 1.0

    while simulation_time < max_time:
        print(f"\n=== Tiempo: {simulation_time:.2f} ===")

        # Mostrar el estado de las estaciones
        for station in stations:
            if station.state == "available":
                print(f"Estación {station.id} disponible para recargar robots")

        # Ejecutar lógica de cada robot
        for robot in robots:
            robot.update_robot_state('available')  # Actualiza el estado según la batería o tarea
            robot.update_actions(world,tasks, stations)  # Determina las acciones disponibles

            for action in robot.actions:
                print(f"Robot {robot.id} ejecuta acción: {action[0]}")
                robot.execute(action)
                print(f"  ➤ Estado: {robot.state}, Posición: {robot.position}, Batería: {robot.battery:.2f}")

        # Avanzar el tiempo en la simulación
        simulation_time += time_step
        time.sleep(1)  # Retardo para ver la simulación paso a paso (puedes comentarlo si lo deseas)

# Ejecutar la simulación
run_simulation(robots, stations, tasks)
