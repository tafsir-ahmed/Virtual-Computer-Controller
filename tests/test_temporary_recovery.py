
from pathlib import Path

from src.agent.recovery_manager import RecoveryManager
from src.agent.agent_memory import AgentMemory


# Simulate an executor without launching real applications

class SimulatedExecutor:

    def __init__(self):
        self.attempts = 0

    def execute_action(self, action):

        self.attempts += 1

        print("Execution attempt:", self.attempts)

        # First attempt fails
        if self.attempts == 1:
            print("Simulated temporary failure")
            return False

        # Second attempt succeeds
        print("Simulated execution successful")
        return True


# Use a separate test memory file
test_memory_file = Path("data/test_recovery_memory.json")

if test_memory_file.exists():
    test_memory_file.unlink()


# Initialize components

executor = SimulatedExecutor()
recovery = RecoveryManager(max_retries=2)
memory = AgentMemory(str(test_memory_file))


action = {
    "action": "launch_application",
    "application": "notepad"
}

goal = {
    "action": "open",
    "application": "notepad"
}


# Execute with recovery

while True:

    result = executor.execute_action(action)

    if result:
        break

    if not recovery.should_retry(action, "temporary"):
        raise RuntimeError("Maximum recovery attempts reached")


# Calculate actual recovery attempts

retry_key = (
    action["action"],
    action["application"]
)

recovery_attempts = recovery.retry_counts.get(retry_key, 0)


# Record the final successful outcome

memory.record_event(
    goal,
    status="success",
    recovery_attempts=recovery_attempts,
    details="Application succeeded after temporary failure"
)


# Test 1: Confirm retry happened

assert executor.attempts == 2

print("TEST 1 PASSED: Recovery retry executed")


# Test 2: Confirm successful result

latest_event = memory.get_latest_event("notepad")

assert latest_event is not None
assert latest_event["status"] == "success"

print("TEST 2 PASSED: Successful outcome recorded")


# Test 3: Confirm recovery count was saved

assert latest_event["recovery_attempts"] == 1

print("TEST 3 PASSED: Recovery attempts saved in memory")


# Test 4: Confirm history persists after reloading

reloaded_memory = AgentMemory(str(test_memory_file))

reloaded_event = reloaded_memory.get_latest_event("notepad")

assert reloaded_event["recovery_attempts"] == 1

print("TEST 4 PASSED: Recovery history survives reload")


# Clean up test file

test_memory_file.unlink()

print("\nALL RECOVERY AND MEMORY INTEGRATION TESTS PASSED!")
