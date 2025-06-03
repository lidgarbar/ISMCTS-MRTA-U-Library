import numpy as np
from typing import *
import random 

class TreeNode:
    def __init__(self, robot_id: int, parent: Optional['TreeNode'] = None, action: Optional[Any] = None, level: int = 0):
        self.robot_id = robot_id                    # ID del robot al que pertenece este nodo
        self.parent = parent                        # Nodo padre
        self.children: Dict[Any, 'TreeNode'] = {}   # Diccionario acción -> nodo hijo
        self.action = action                        # Acción tomada para llegar a este nodo
        self.visits = 0                             # Número de visitas (para UCB)
        self.value = 0.0                            # Valor acumulado (recompensas)
        self.level = level                          # Nivel en el árbol 

    def is_leaf(self) -> bool:
        return len(self.children) == 0

    def add_child(self, action: Any, child_node: 'TreeNode'):
        self.children[action] = child_node

    '''    
    def best_child(self, available_actions: List[Tuple[str, object]], exploration_param: float = 1.41) -> Tuple[str, object]:
                
        "Devuelve la mejor acción basada en UCB1. Si hay acciones no exploradas, expande una."
        
        # Encuentra acciones no exploradas
        unexplored = [action for action in available_actions if action not in self.children]

        if unexplored:
            # Devuelve una acción no explorada 
            return random.choice(unexplored)

        # Si todas las acciones ya fueron exploradas, aplica UCB1 para seleccionar la mejor
        def ucb_score(child: TreeNode) -> float:
            if child.visits == 0:
                return float('inf')
            return (child.value / child.visits) + exploration_param * ((2 * np.log(self.visits)) / child.visits) ** 0.5

        # Aplica UCB1 sobre los hijos existentes
        best = max(self.children.items(), key=lambda item: ucb_score(item[1]))[0]  # item = (action, child)
        return best
    '''
    def best_child(self, available_actions: List[Tuple[str, object]],exploration_param: float = 1.41) -> Optional[Tuple[str, object]]:
        """
        Devuelve la mejor acción basada en UCB1. Si hay acciones no exploradas, elige una al azar.
        Si no hay acciones válidas o hijos, devuelve None.
        """
        # 1) Si no hay acciones disponibles, nada que elegir
        if not available_actions:
            return None

        # 2) Si hay acciones aún no exploradas, expandimos una de ellas
        unexplored = [a for a in available_actions if a not in self.children]
        if unexplored:
            return random.choice(unexplored)

        # 3) Si no hay ningún hijo (y tampoco unexplored), devolvemos None
        if not self.children:
            return None

        # 4) Todas las acciones exploradas: aplicar UCB1
        def ucb_score(child: 'TreeNode') -> float:
            if child.visits == 0:
                return float('inf')
            return (child.value / child.visits) + exploration_param * (
                (2 * np.log(self.visits)) / child.visits
            ) ** 0.5

        # `self.children.items()` no está vacío porque revisamos más arriba
        # Seleccionamos la acción cuyo nodo hijo maximize UCB1
        best_action = max(
            self.children.items(),
            key=lambda item: ucb_score(item[1])
        )[0]
        return best_action

    def update(self, reward: float):
        """
        Actualiza valor y visitas con la recompensa obtenida.
        """
        self.visits += 1
        self.value += reward

    def path_from_root(self) -> List['TreeNode']:
        """
        Devuelve la ruta desde la raíz hasta este nodo.
        """
        node = self
        path = []
        while node is not None:
            path.append(node)
            node = node.parent
        return list(reversed(path))

    def logger_print(self) -> str:
        """
        Devuelve una representación en cadena del nodo para el registro.
        """
        return f"TreeNode(robot_id={self.robot_id}, action={self.action}, visits={self.visits}, value={self.value} children={len(self.children)})"
    
    def logger_print_full_tree(self, indent: int = 0) -> str:
        """
        Devuelve una representación en cadena de todo el árbol desde este nodo hacia abajo.
        """
        # Usamos indentación para mostrar la jerarquía del árbol
        output = "  " * indent + self.logger_print() + "\n"
        # Recorremos los hijos y aplicamos recursión para imprimirlos
        for action, child in self.children.items():
            output += child.logger_print_full_tree(indent + 1)
        return output

    def get_best_action(self):
        if not self.children:
            return None
        return max(
            self.children.items(),
            key=lambda item: item[1].value / item[1].visits if item[1].visits > 0 else float('-inf')
        )[0]