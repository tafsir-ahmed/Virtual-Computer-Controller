
from src.agent.recovery_manager import RecoveryManager


class SimulatedExecutor:

    def __init__(self):
        self.attempts = 0

    def execute_action(self, action):

        self.attempts += 1

        print(f"\nExecution attempt {self.attempts}")

        # Simulate failure on the first attempt
        if self.attempts == 1:
            print("Simulated temporary failure.")
            return False

        # Simulate success on the second attempt
        print("Simulated execution success.")
        return True


executor = SimulatedExecutor()
recovery = RecoveryManager(max_retries=2)

action = {
    "action": "launch_application",
    "application": "notepad"
}


# Execute until success or recovery is exhausted
while True:

    result = executor.execute_action(action)

    if result:
        recovery.reset(action)
        print("\nTEST PASSED: Agent recovered successfully")
        break

    retry = recovery.should_retry(action, "temporary")

    if not retry:
        raise RuntimeError("Agent could not recover")


assert executor.attempts == 2

print("TEST PASSED: Exactly two execution attempts")
print("\nALL TEMPORARY RECOVERY TESTS PASSED!")
