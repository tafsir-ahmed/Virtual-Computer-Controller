
import time

from src.agent.task_executor import TaskExecutor
from src.agent.computer_observer import ComputerObserver
from src.agent.verifier import Verifier
from src.agent.task_planner import TaskPlanner
from src.agent.decision_engine import DecisionEngine
from src.agent.recovery_manager import RecoveryManager
from src.agent.agent_memory import AgentMemory


executor = TaskExecutor()
observer = ComputerObserver()
verifier = Verifier()
planner = TaskPlanner()
decision_engine = DecisionEngine()
recovery = RecoveryManager(max_retries=2)
memory = AgentMemory()


# Step 1: Inspect previous execution history

previous_event = memory.get_latest_event("notepad")

if previous_event is not None:

    print("\nPrevious Notepad execution:")
    print("Status:", previous_event["status"])
    print("Recovery attempts:", previous_event["recovery_attempts"])

else:

    print("\nNo previous Notepad execution found.")


previous_failures = memory.count_failures("notepad")

print("Previous Notepad failures:", previous_failures)


# Step 2: Define the user's goal

goal = {
    "application": "notepad",
    "action": "open"
}

launch_action = {
    "action": "launch_application",
    "application": "notepad"
}


try:

    # Step 3: Observe the computer

    application_running = observer.is_application_running(
        goal["application"]
    )

    print("\nNotepad already running:", application_running)


    # Step 4: Create a conditional plan

    plan = planner.create_plan(
        goal,
        application_running=application_running
    )

    print("\nGenerated plan:")

    for step in plan:
        print(step)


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

                print("\nVerification failed. Attempting recovery.")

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

            completed_steps.add(action["step"])


    # Step 6: Record successful execution

    retry_key = (
        launch_action["action"],
        launch_action["application"]
    )

    recovery_attempts = recovery.retry_counts.get(retry_key, 0)

    memory.record_event(
        goal,
        status="success",
        recovery_attempts=recovery_attempts,
        details="Application opened and verified successfully"
    )

    recovery.reset(launch_action)

    print("\nALL AGENT WORKFLOW STEPS COMPLETED!")


except Exception as error:

    # Step 7: Record failed execution

    retry_key = (
        launch_action["action"],
        launch_action["application"]
    )

    recovery_attempts = recovery.retry_counts.get(retry_key, 0)

    memory.record_event(
        goal,
        status="failed",
        recovery_attempts=recovery_attempts,
        details=str(error)
    )

    print("\nAGENT WORKFLOW FAILED:", error)

    raise
