
import time

from src.agent.goal_manager import GoalManager
from src.agent.task_planner import TaskPlanner
from src.agent.decision_engine import DecisionEngine
from src.agent.task_executor import TaskExecutor
from src.agent.computer_observer import ComputerObserver
from src.agent.verifier import Verifier
from src.agent.recovery_manager import RecoveryManager
from src.agent.agent_memory import AgentMemory


class DesktopAgent:

    def __init__(self):

        self.goal_manager = GoalManager()
        self.planner = TaskPlanner()
        self.decision_engine = DecisionEngine()
        self.executor = TaskExecutor()
        self.observer = ComputerObserver()
        self.verifier = Verifier()
        self.recovery = RecoveryManager(max_retries=2)
        self.memory = AgentMemory()

        print("\nDesktop Agent initialized successfully!")

    def show_help(self):

        print("\n========== AVAILABLE COMMANDS ==========")
        print("open calculator")
        print("open notepad")
        print("open file explorer")
        print("create a new Notepad file called notes.txt")
        print("write Hello World in Notepad")
        print("write Hello World in Notepad and save as notes.txt")
        print("delete notes.txt")
        print("save as notes.txt")
        print("history")
        print("help")
        print("exit")
        print("========================================")

    def show_history(self):

        history = self.memory.get_history()

        if not history:
            print("\nNo previous tasks found.")
            return

        print("\n========== TASK HISTORY ==========")

        for event in history[-10:]:

            print("\nApplication:", event["application"])
            print("Action:", event["action"])
            print("Status:", event["status"])
            print("Recovery attempts:", event["recovery_attempts"])
            print("Details:", event["details"])
            print("Timestamp:", event["timestamp"])

        print("\n==================================")

    def execute_goal(self, user_input):

        goal = self.goal_manager.process_goal(user_input)

        if goal is None:
            print("\nI could not understand that command.")
            print("Type 'help' to see supported commands.")
            return

        application = goal["application"]

        launch_action = {
            "action": "launch_application",
            "application": application
        }

        self.recovery.reset(launch_action)

        print("\nGoal received:")
        print(goal)

        try:

            # Step 1: Observe the computer.

            application_running = (
                self.observer.is_application_running(application)
            )

            # Explorer may already be running as part of Windows.
            if application == "file_explorer":
                application_running = False

            print("\nApplication running:", application_running)

            # Step 2: Generate the execution plan.

            plan = self.planner.create_plan(
                goal,
                application_running=application_running
            )

            if not plan:
                raise RuntimeError(
                    "Could not generate an execution plan"
                )

            print("\nGenerated plan:")

            for step in plan:
                print(step)

            # Step 3: Execute the plan.

            completed_steps = set()

            while True:

                action = self.decision_engine.get_next_action(
                    plan,
                    completed_steps
                )

                if action is None:
                    break

                action_type = action["action"]

                print("\nNext action:", action_type)

                # Launch an application.

                if action_type == "launch_application":

                    while not self.executor.execute_action(action):

                        if application not in self.executor.applications:
                            failure_type = "permanent"
                        else:
                            failure_type = "temporary"

                        if not self.recovery.should_retry(
                            action,
                            failure_type
                        ):
                            raise RuntimeError(
                                f"Could not launch {application}"
                            )

                        print("Retrying application launch...")

                    time.sleep(2)

                # Verify that an application is running.

                elif action_type == "verify_application":

                    result = self.verifier.verify_application_opened(
                        application,
                        self.observer
                    )

                    while not result:

                        print("\nVerification failed.")

                        if not self.recovery.should_retry(
                            launch_action,
                            "verification"
                        ):
                            raise RuntimeError(
                                f"Could not verify {application}"
                            )

                        print("Attempting recovery...")

                        if not self.executor.execute_action(
                            launch_action
                        ):
                            raise RuntimeError(
                                "Recovery launch attempt failed"
                            )

                        time.sleep(2)

                        result = self.verifier.verify_application_opened(
                            application,
                            self.observer
                        )

                # Write text into the active Notepad document.

                elif action_type == "write_text":

                    if not self.executor.execute_action(action):
                        raise RuntimeError(
                            "Could not write text in Notepad"
                        )

                # Save the current Notepad document.

                elif action_type == "save_file":

                    if not self.executor.execute_action(action):
                        raise RuntimeError(
                            "Could not save the Notepad document"
                        )

                # Create a new text file.

                elif action_type == "create_file":

                    result = self.executor.create_file(
                        action["filename"]
                    )

                    if not result:
                        raise RuntimeError(
                            "Could not create the Notepad file"
                        )

                # Delete a text file.

                elif action_type == "delete_file":

                    result = self.executor.delete_file(
                        action["filename"]
                    )

                    if not result:
                        raise RuntimeError(
                            "Could not delete the requested file"
                        )

                # Verify that a file exists.

                elif action_type == "verify_file":

                    result = self.verifier.verify_file_saved(
                        action["filename"],
                        self.executor.output_directory
                    )

                    if not result:
                        raise RuntimeError(
                            "The file could not be verified"
                        )

                # Verify that a file was deleted.

                elif action_type == "verify_file_deleted":

                    result = self.verifier.verify_file_deleted(
                        action["filename"],
                        self.executor.output_directory
                    )

                    if not result:
                        raise RuntimeError(
                            "File deletion could not be verified"
                        )

                else:

                    raise RuntimeError(
                        f"Unsupported planned action: {action_type}"
                    )

                completed_steps.add(action["step"])

            # Step 4: Record successful execution.

            retry_key = (
                launch_action["action"],
                launch_action["application"]
            )

            attempts = self.recovery.retry_counts.get(
                retry_key,
                0
            )

            self.memory.record_event(
                goal,
                status="success",
                recovery_attempts=attempts,
                details="Agent task workflow completed successfully"
            )

            self.recovery.reset(launch_action)

            print("\n====================================")
            print("AGENT TASK COMPLETED SUCCESSFULLY!")
            print("====================================")

            if application == "file_explorer":
                print(
                    "Note: Explorer verification checks its process, "
                    "not the creation of a new window."
                )

        except Exception as error:

            # Record failed execution.

            retry_key = (
                launch_action["action"],
                launch_action["application"]
            )

            attempts = self.recovery.retry_counts.get(
                retry_key,
                0
            )

            self.memory.record_event(
                goal,
                status="failed",
                recovery_attempts=attempts,
                details=str(error)
            )

            print("\nAGENT TASK FAILED:", error)

    def run(self):

        print("\n========================================")
        print(" HYBRID INTELLIGENT COMPUTER AGENT")
        print("========================================")

        print("Type 'help' to see available commands.")

        while True:

            user_input = input("\nYou: ").strip()

            if not user_input:
                continue

            command = user_input.lower()

            if command == "exit":
                print("\nAgent shutting down.")
                break

            elif command == "help":
                self.show_help()

            elif command == "history":
                self.show_history()

            else:
                print("\nAgent: Processing your request...")
                self.execute_goal(user_input)


if __name__ == "__main__":

    agent = DesktopAgent()
    agent.run()
