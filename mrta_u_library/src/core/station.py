# Vamos a crear la clase estación que va a contener la información de la estación, el id, la posición, el estado y la función de carga.
# La función de carga puede ser una función de probabilidad o una función determinista. 
# La clase station recibe de la interfaz y debe contener la funcion de cargar que recibe un robot

from mrta_u_library.src.core.interfaces import StationInterface
from typing import *
from mrta_u_library.src.core.robot import Robot

class Station(StationInterface):
    """
    Clase que representa una estación de carga para los robots.
    """
    def __init__(self, id: int, position: Tuple[float, float], state: str = 'available',
                 capacity: int = 100, recharge_function: Callable = None) -> None:
        """
        Inicializa la estación con su ID, posición, estado y capacidad de carga.

        :param id: Identificador único de la estación.
        :param position: Posición de la estación en el espacio (x, y).
        :param state: Estado actual de la estación (disponible, ocupada, etc.).
        :param capacity: Capacidad máxima de carga de la estación.
        :param recharge_function: Función que define cómo se recarga un robot.
        """        
        self.id = id
        self.position = position    
        self.state = state
        self.capacity = capacity
        self.recharge_function = recharge_function if recharge_function else lambda x: min(x, capacity)

    def recharge(self, robot: Robot) -> bool:
        """
        Recarga la batería del robot en la estación.

        :param robot: Robot a recargar.
        :return: True si la recarga fue exitosa, False de lo contrario.
        """
        if self.state == 'recharging' & robot.battery < self.capacity & robot.position == self.position: 
            robot.battery = self.recharge_function(robot.battery)
            return True
        return False

  