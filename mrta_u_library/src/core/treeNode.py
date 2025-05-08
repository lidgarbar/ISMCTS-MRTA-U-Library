import numpy as np
from typing import Dict, Any, List, Optional

class TreeNode:
    def __init__(self, robot_id: int, parent: Optional['TreeNode'] = None, action: Optional[Any] = None, level: int = 0):
        self.robot_id = robot_id              # ID del robot al que pertenece este nodo
        self.parent = parent                  # Nodo padre
        self.children: Dict[Any, 'TreeNode'] = {}  # Diccionario acción -> nodo hijo
        self.action = action                  # Acción tomada para llegar a este nodo
        self.visits = 0                       # Número de visitas (para UCB)
        self.value = 0.0                      # Valor acumulado (recompensas)
        self.level = level                    # Nivel en el árbol 

    def is_leaf(self) -> bool:
        return len(self.children) == 0

    def add_child(self, action: Any, child_node: 'TreeNode'):
        self.children[action] = child_node

    def best_child(self, exploration_param: float = 1.41) -> Optional['TreeNode']:
        """
        Selecciona el mejor hijo según UCB1 (Upper Confidence Bound).
        """
        if not self.children:
            return None

        def ucb_score(child: TreeNode) -> float:
            if child.visits == 0:
                return float('inf')
            return (child.value / child.visits) + exploration_param * ( (2 * np.log(self.visits)) / child.visits )**0.5

        return max(self.children.values(), key=ucb_score)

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
