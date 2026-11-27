
from src.agent.agent_memory import AgentMemory
from pathlib import Path


# Use a separate test memory file
test_file = Path("data/test_failure_memory.json")

if test_file.exists():
    test_file.unlink()

memory = AgentMemory(str(test_file))


# Record a simulated failure
action = {
    "application": "calculator",
    "action": "open"
}

memory.record_event(
    action,
    status="failed",
    recovery_attempts=2,
    details="Simulated application launch failure"
)


# Test 1: Retrieve the failed event
latest_event = memory.get_latest_event("calculator")

assert latest_event is not None
assert latest_event["status"] == "failed"

print("TEST 1 PASSED: Previous failure retrieved")


# Test 2: Count failures
failure_count = memory.count_failures("calculator")

assert failure_count == 1

print("TEST 2 PASSED: Failure count is correct")


# Test 3: Retrieve recovery information
assert latest_event["recovery_attempts"] == 2

print("TEST 3 PASSED: Recovery attempts retrieved")


# Test 4: Ensure Notepad history is separate
assert memory.get_latest_event("notepad") is None

print("TEST 4 PASSED: Application histories remain separate")


# Clean up
test_file.unlink()

print("\nALL FAILURE MEMORY TESTS PASSED!")
