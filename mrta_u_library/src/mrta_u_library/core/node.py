import math
import random
from typing import Any, Dict, List, Optional, Tuple

def action_key(action: Tuple[str, object]) -> Tuple:
    """
    Normalize an action to use as a key in node.action_children.
    Returns an immutable tuple, e.g., ('take_task', task.id).

    :param action: Tuple containing (action_type, target_object)
    :returns: Tuple used as a dictionary key for the action
    """
    kind, target = action
    key_target = getattr(target, "id", None)
    if key_target is None:
        key_target = getattr(target, "task_id", None)
    if key_target is None:
        key_target = str(target)
    return (kind, key_target)


class Node:
    """
    IS-MCTS Node with explicit separation between action_children and outcome_children.
    Preserves the insertion order in children_order.
    """
    def __init__(self,
                 robot_id: int,
                 parent: Optional['Node'] = None,
                 action: Optional[Any] = None,
                 outcome: Optional[Any] = None,
                 node_type: str = "action",
                 level: int = 0):
        """
        Initialize a Node.

        :param robot_id: ID of the robot associated with this node
        :param parent: Parent node, if any
        :param action: Action associated with this node (if node_type is "action")
        :param outcome: Outcome associated with this node (if node_type is "chance")
        :param node_type: Either "action" or "chance"
        :param level: Depth level of the node in the tree
        """
        self.robot_id = robot_id
        self.parent = parent
        self.node_type = node_type  # "action" o "chance"
        self.action = action
        self.outcome = outcome
        self.level = level
        self.visits = 0
        self.value = 0.0
        # separación clara de hijos por tipo (dicts para acceso rápido)
        self.action_children: Dict[Tuple, 'Node'] = {}   # keys: action_key(action)
        self.outcome_children: Dict[Any, 'Node'] = {}    # keys: outcome (True/False,...)
        # preserva el orden en que se añadieron los hijos: list of tuples ('action'|'outcome', key)
        self.children_order: List[Tuple[str, Any]] = []
        # referencia a la raiz
        self.root = parent.root if parent else self
        self.available_count = 0
        # cache de la clave de la acción si existe
        self._action_key = action_key(action) if action is not None else None

    # ---------- Add children ----------
    def add_action_child(self, action: Tuple[str, object], child_node: 'Node'):
        """
        Add a child node for an action.

        :param action: Tuple (action_type, target)
        :param child_node: Node to be added as a child
        """
        key = action_key(action)
        child_node.parent = self
        child_node.root = self.root
        child_node.node_type = "action"
        child_node.action = action
        child_node._action_key = key
        # si ya existía, la sobreescribimos (no duplicamos en children_order)
        already = key in self.action_children
        self.action_children[key] = child_node
        if not already:
            self.children_order.append(('action', key))

    def add_outcome_child(self, outcome: Any, child_node: 'Node'):
        """
        Add a child node for an outcome.

        :param outcome: Outcome value (True/False or other)
        :param child_node: Node to be added as a child
        """
        child_node.parent = self
        child_node.root = self.root
        child_node.node_type = "chance"
        child_node.outcome = outcome
        already = outcome in self.outcome_children
        self.outcome_children[outcome] = child_node
        if not already:
            self.children_order.append(('outcome', outcome))

    def add_child(self, key: Any, child_node: 'Node'):
        """
        Add a child node based on key type.
        If key is a tuple -> action child, otherwise -> outcome child.

        :param key: Tuple for action child, anything else for outcome child
        :param child_node: Node to be added
        """
        if isinstance(key, tuple):
            self.add_action_child(key, child_node)
        else:
            self.add_outcome_child(key, child_node)

    # ---------- Getters ----------
    def has_child_with_action(self, action: Tuple[str, object]) -> bool:
        """
        Check if a child with the given action exists.

        :param action: Action tuple
        :returns: True if child exists, False otherwise
        """
        return action_key(action) in self.action_children

    def get_child_with_action(self, action: Tuple[str, object]) -> Optional['Node']:
        """
        Get child node with the given action.

        :param action: Action tuple
        :returns: Node or None if not found
        """
        return self.action_children.get(action_key(action))

    def has_child_with_outcome(self, outcome: Any) -> bool:
        """
        Check if a child with the given outcome exists.

        :param outcome: Outcome value
        :returns: True if child exists, False otherwise
        """
        return outcome in self.outcome_children

    def get_child_with_outcome(self, outcome: Any) -> Optional['Node']:
        """
        Get child node with the given outcome.

        :param outcome: Outcome value
        :returns: Node or None if not found
        """
        return self.outcome_children.get(outcome)

    # ---------- UCT / selection ----------
    def best_child(self, available_actions: List[Tuple[str, object]], exploration_param: float = 1.41) -> Optional[Tuple[str, object]]:
        """
        Return the best action among available_actions using UCB.
        If unexplored actions exist -> return a random unexplored action.
        Otherwise, compute UCB on action_children filtered by available_actions.

        :param available_actions: List of currently available actions
        :param exploration_param: UCB exploration parameter
        :returns: Best action tuple or None if no actions available
        """
        if not available_actions:   # Si no tiene ninguna disponible 
            return None             # No devolvemos nada

        avail_keys = [action_key(a) for a in available_actions] # Cogemos el action key de la accion (tupla tipo accion, id objetivo)

        # acciones no exploradas
        unexplored = [a for a, k in zip(available_actions, avail_keys) if k not in self.action_children]    # Aquellas acciones que no estén en los hijos
        if unexplored:                          # Si hay acciones sin explorar
            return random.choice(unexplored)    # Devolvemos una random 

        # Filtrar action children que están actualmente disponibles
        action_children = [child for k, child in self.action_children.items() if k in avail_keys]
        if not action_children: # Si no hay acciones disponibles 
            return None         # No devolvemos nada 

        def ucb_score(child: 'Node') -> float:      # Definimos el score ucb como el calculo del parametro de exploracion y exploracion
            if child.visits == 0:
                return float('inf')
            mean = child.value / child.visits
            nprime = max(1, child.available_count)
            return mean + exploration_param * math.sqrt(math.log(nprime) / child.visits)

        best = max(action_children, key=ucb_score)  # Calculamos el mejor hijo con dicho parametro
        return best.action                          # Y lo devolvemos

    # ---------- exploration helpers ----------
    def get_unexplored_actions(self, state: Any, available_actions: List[Tuple]) -> List[Any]:
        """
        Returns the actions in available_actions that are NOT present in action_children.

        :param state: Current state of the world (not used directly here, but could be for filtering)
        :param available_actions: List of all actions available to the robot
        :returns: List of actions not yet explored in this node
        """
        unexplored = []
        for action in available_actions:
            if action_key(action) not in self.action_children:
                unexplored.append(action)
        return unexplored

    def get_children_for_state(self, state: Any) -> List['Node']:
        """
        Returns the action-type children compatible with the current state.
        It updates the robot's available actions and filters action_children by those actions.

        :param state: Current world state containing robots, tasks, and stations
        :returns: List of child nodes corresponding to available actions
        """
        robot = state.robots[self.robot_id]
        robot.update_actions(state, state.tasks, state.stations)
        avail_keys = {action_key(a) for a in robot.actions}
        # devolver action_children filtradas por disponibilidad
        return [child for k, child in self.action_children.items() if k in avail_keys]

    # ---------- update / backup ----------
    def update(self, reward: float):
        """
        Update the node statistics after a simulation or rollout.

        :param reward: Reward obtained from the simulation
        :returns: None
        """
        self.visits += 1
        self.value += reward

    # ---------- printing helpers ----------
    def _format_action_for_print(self, action: Optional[Tuple[str, object]]) -> str:
        """
        Formats an action tuple into a readable string for printing.

        :param action: Action tuple to format
        :returns: String representation of the action
        """
        if action is None:
            return "None"
        try:
            kind = action[0]
            target = action[1]
            target_id = getattr(target, "id", None)
            if target_id is None:
                # si es robot y tiene 'id' en otro atributo
                target_id = getattr(target, "task_id", None)
            if target_id is None:
                target_str = str(target)
            else:
                target_str = str(target_id)
            return f"('{kind}', {target_str})"
        except Exception:
            return str(action)

    def logger_print(self) -> str:
        """
        Compact print for a single node.
        For action nodes, shows ACTION=('take_task', 7) instead of the full object.

        :returns: Formatted string representing the node
        """
        if self.node_type == "action":
            action_repr = self._format_action_for_print(self.action)
            label = f"ACTION={action_repr}"
        else:
            label = f"OUTCOME={self.outcome}"
        return (f"Node(type={self.node_type}, robot_id={self.robot_id}, {label}, "
                f"visits={self.visits}, value={self.value}, action_children={len(self.action_children)}, outcome_children={len(self.outcome_children)})")

    def logger_print_full_tree(self, indent: int = 0) -> str:
        """
        Print the full subtree, respecting the insertion order in children_order.
        children_order stores ('action'|'outcome', key) to iterate in order.

        :param indent: Number of spaces to indent per tree level
        :returns: Formatted string representing the full subtree
        """
        out = "  " * indent + self.logger_print() + "\n"

        for kind, key in self.children_order:
            if kind == 'action':
                child = self.action_children.get(key)
            else:
                child = self.outcome_children.get(key)
            if child is None:
                # seguridad: si por alguna razón no existe (coherencia rota), lo saltamos
                continue
            out += child.logger_print_full_tree(indent + 1)
        return out
