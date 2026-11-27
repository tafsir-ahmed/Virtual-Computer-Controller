
import time

from src.agent.task_executor import TaskExecutor
from src.agent.computer_observer import ComputerObserver
from src.agent.verifier import Verifier
from src.agent.task_planner import TaskPlanner
from src.agent.decision_engine import DecisionEngine
from src.agent.recovery_manager import RecoveryManager


executor = TaskExecutor()
observer = ComputerObserver()
verifier = Verifier()
planner = TaskPlanner()
decision_engine = DecisionEngine()
recovery = RecoveryManager(max_retries=2)


# Step 1: Define the user's goal
goal = {
    "application": "notepad",
    "action": "open"
}


# Step 2: Observe the computer
application_running = observer.is_application_running("notepad")

print("\nNotepad already running:", application_running)


# Step 3: Create a conditional plan
plan = planner.create_plan(
    goal,
    application_running=application_running
)

print("\nGenerated plan:")
for step in plan:
    print(step)


# Step 4: Prepare the launch action
launch_action = {
    "action": "launch_application",
    "application": "notepad"
}


# Step 5: Execute the plan
completed_steps = set()

while True:

    action = decision_engine.get_next_action(
        plan,
        completed_steps
    )

    if action is None:
        break

    print("\nExecuting:", action["action"])

    if action["action"] == "launch_application":

        while True:

            result = executor.execute_action(action)

            if result:
                time.sleep(2)
                break

            if action["application"] not in executor.applications:
                failure_type = "permanent"
            else:
                failure_type = "temporary"

            if not recovery.should_retry(action, failure_type):
                raise RuntimeError("Application launch failed")

        completed_steps.add(action["step"])

    elif action["action"] == "verify_application":

        result = verifier.verify_application_opened(
            action["application"],
            observer
        )

        while not result:

            print("Verification failed. Attempting recovery.")

            if not recovery.should_retry(
                launch_action,
                "verification"
            ):
                raise RuntimeError("Application verification failed")

            launch_result = executor.execute_action(launch_action)

            if not launch_result:

                if action["application"] not in executor.applications:
                    failure_type = "permanent"
                else:
                    failure_type = "temporary"

                if not recovery.should_retry(
                    launch_action,
                    failure_type
                ):
                    raise RuntimeError("Recovery launch failed")

            time.sleep(2)

            result = verifier.verify_application_opened(
                action["application"],
                observer
            )

        recovery.reset(launch_action)
        completed_steps.add(action["step"])


print("\nALL AGENT WORKFLOW STEPS COMPLETED!")
