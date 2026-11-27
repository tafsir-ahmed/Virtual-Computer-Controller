
import time

from src.agent.task_executor import TaskExecutor
from src.agent.computer_observer import ComputerObserver
from src.agent.verifier import Verifier
from src.agent.task_planner import TaskPlanner
from src.agent.decision_engine import DecisionEngine


executor = TaskExecutor()
observer = ComputerObserver()
verifier = Verifier()
planner = TaskPlanner()
decision_engine = DecisionEngine()


# Step 1: Define the user's goal
goal = {
    "application": "notepad",
    "action": "open"
}


# Step 2: Observe the computer
application_running = observer.is_application_running(
    "notepad"
)

print("\nNotepad already running:", application_running)


# Step 3: Create a conditional plan
plan = planner.create_plan(
    goal,
    application_running=application_running
)

print("\nGenerated plan:")
for step in plan:
    print(step)


# Step 4: Execute the plan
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

        result = executor.execute_action(action)

        if not result:
            raise RuntimeError("Application launch failed")

        time.sleep(2)

    elif action["action"] == "verify_application":

        result = verifier.verify_application_opened(
            action["application"],
            observer
        )

        if not result:
            raise RuntimeError("Application verification failed")

    completed_steps.add(action["step"])


print("\nALL AGENT WORKFLOW STEPS COMPLETED!")
