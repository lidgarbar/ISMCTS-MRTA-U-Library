# encoding: utf-8
import logging
import random
from ..core.interfaces import SimulationInterface
from ..core.state import State
from ..core.robot import Robot
from ..core.world import World


class Simulation_Random(SimulationInterface):
    def sim(self, state: State, world: World):
        """
        Simulates the system using a random policy.

        :param state: Current simulation state containing robots, tasks, and global parameters.
        :param world: World object with environment configuration and time step.
        """
        logging.info("RANDOM: Starting random simulation.")
        logging.debug(f"RANDOM: Initial state -> Budget: {state.budget} | Time: {state.time}")

        while not state.is_finished():
            logging.debug(f"RANDOM: Current budget: {state.budget} | Current time: {state.time}")

            # 1) Process finalizations / update robot availability at current time
            for r in state.robots:
                r.update_availability(state)

            # 2) Decision + execution
            for robot in state.robots:
                # Update available actions with the refreshed state
                robot.update_actions(state, state.tasks, world.stations)
                logging.debug(f"RANDOM: Robot {robot.id} - Available actions: "
                              f"{[(a[0], getattr(a[1],'id',a[1])) for a in robot.actions]}")

                # Only decide if robot is available and without a current task
                if robot.state != 'available' or robot.task is not None:
                    logging.debug(f"RANDOM: Robot {robot.id} skipped (state={robot.state}, "
                                  f"task={'yes' if robot.task else 'no'})")
                    continue

                action = self._random_action(robot)
                if action is None:
                    logging.debug(f"RANDOM: Robot {robot.id} has no available actions.")
                    continue

                try:
                    outcome, state = robot.execute(state, action)
                except Exception as e:
                    logging.error(f"RANDOM: Error executing {action} for robot {robot.id}: {e}")
                    continue

                if action[0] == "take_task":
                    # Ensure the task is properly reflected in the state 
                    task_ref = action[1]
                    task_id = getattr(task_ref, "id", None)
                    if task_id is not None:
                        task_in_state = next((t for t in state.tasks if t.id == task_id), None)
                        if task_in_state is not None:
                            if getattr(task_in_state, "time_assigned", None) is None:
                                task_in_state.time_assigned = state.time
                            task_in_state.state = "assigned"
                            robot.task = task_in_state
                    logging.info(f"RANDOM: Robot {robot.id} -> take_task {getattr(robot.task,'id', None)} "
                                 f"outcome={outcome}")
                else:
                    logging.info(f"RANDOM: Robot {robot.id} executed action '{action[0]}' outcome={outcome}")

            # 3) Mark expired tasks at current time
            for task in state.tasks:
                if task.time_deadline < state.time and task.state not in ("completed", "expired"):
                    logging.debug(f"RANDOM: Task {task.id} with deadline {task.time_deadline} expired at t={state.time}")
                    task.state = "expired"

            # 4) Advance state
            state.time += world.time_step
            state.budget -= world.time_step
            state.id += 1
            logging.info(f"State updated Random -> {state.log_print()}")

        logging.info(f"Final Random {state.finalizado()}")

    def _random_action(self, robot: Robot):
        """
        Chooses a random action for a robot:
        - Prioritizes 'take_task' if there are unassigned tasks.
        - If no 'take_task' is available, picks any action randomly.

        :param robot: Robot for which the action will be selected.
        :return: A tuple representing the selected action, or None if no actions are available.
        """
        if not robot.actions:
            return None

        take_tasks = [a for a in robot.actions
                      if a[0] == "take_task" and getattr(a[1], "state", None) == "unassigned"]
        if take_tasks:
            return random.choice(take_tasks)

        return random.choice(robot.actions)
