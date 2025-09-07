# encoding: utf-8
import logging
from typing import Optional, List

from ..core.interfaces import SimulationInterface
from ..core.state import State
from ..core.robot import Robot
from ..core.task import Task
from ..core.world import World

class Simulation_Greedy(SimulationInterface):
    def sim(self, state: State, world: World):
        """
        Run the greedy simulation until the state is finished.

        :param state: Current simulation state to be advanced.
        :param world: World instance containing tasks, stations and time_step.
        :returns: None
        """
        logging.info("Starting simulation with Greedy algorithm.")
        logging.debug(f"Initial simulation state: Budget: {state.budget} | Time: {state.time}")

        while not state.is_finished():
            logging.debug(f"Current budget: {state.budget} | Time: {state.time}")

            # --- 1) First update availability of all robots to process completions ---
            for r in state.robots:
                r.update_availability(state)

            # --- 2) Decision/execution phase: each available robot tries to pick a greedy action ---
            for robot in state.robots:
                # Ensure robot actions are up-to-date before deciding
                robot.update_actions(state, state.tasks, world.stations)

                # Only available robots without a running task decide now
                if robot.state != 'available' or robot.task is not None:
                    logging.debug(f"Robot {robot.id} skipped (state={robot.state}, task={'yes' if robot.task else 'no'})")
                    continue

                # Choose greedy action
                selected_action = self.greedy_policy(robot)
                logging.debug(f"Robot {robot.id} - Greedy selected action: {selected_action}")

                if selected_action is None:
                    logging.debug(f"Robot {robot.id} has no selectable actions.")
                    continue

                # Execute the action using the primitive 'execute' (operates on the given state)
                try:
                    outcome, _ = robot.execute(state, selected_action)
                except Exception as e:
                    logging.error(f"Error executing action {selected_action} for robot {robot.id}: {e}")
                    continue

                # If it was 'take_task', robot.execute should have assigned task.time_assigned and robot.task in the state
                if selected_action[0] == "take_task":
                    task_ref = selected_action[1]
                    task_in_state = None
                    try:
                        task_id = getattr(task_ref, "id", None)
                        if task_id is not None:
                            task_in_state = next((t for t in state.tasks if t.id == task_id), None)
                    except Exception:
                        task_in_state = None

                    if task_in_state is not None:
                        logging.info(f"Robot {robot.id} assigned task {task_in_state.id} (deadline={task_in_state.time_deadline})")
                    else:
                        logging.info(f"Robot {robot.id} executed 'take_task' -> robot.task = {getattr(robot.task,'id',None)}")
                else:
                    logging.info(f"Robot {robot.id} executed action '{selected_action[0]}' outcome={outcome}")

                # finish_task / completion evaluation will be handled by update_availability when time advances

            # --- 3) Update tasks that expired at current time ---
            for task in state.tasks:
                if task.time_deadline < state.time and task.state not in ('completed', 'expired'):
                    logging.debug(f"Task {task.id} with deadline {task.time_deadline} expired at t={state.time}")
                    task.state = 'expired'

            # --- 4) Advance time and consume budget ---
            state.time += world.time_step
            state.budget -= world.time_step
            state.id += 1

            logging.info(f"State updated Greedy: {state.log_print()}")

        logging.info(f"Final Greedy {state.finalizado()}")

    def greedy_policy(self, robot: Robot) -> Optional[tuple]:
        """
        Select the 'take_task' action whose task has the nearest deadline among
        available actions of the robot. If no 'take_task' exists, return a fallback
        action (e.g. 'end' or 'recharge') if any, otherwise None.

        :param robot: Robot instance for which to select a greedy action.
        :returns: Selected action tuple or None.
        """
        best_action = None
        min_deadline = float('inf')
        fallback_action = None

        for action in robot.actions:
            kind = action[0]
            target = action[1]

            if kind == "take_task":
                task_obj = target
                try:
                    if getattr(task_obj, "state", None) == 'unassigned':
                        dl = getattr(task_obj, "time_deadline", float('inf'))
                        if dl < min_deadline:
                            min_deadline = dl
                            best_action = action
                except Exception:
                    continue
            else:
                if fallback_action is None:
                    fallback_action = action

        return best_action if best_action is not None else fallback_action
