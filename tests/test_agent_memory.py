
import os

from src.agent.agent_memory import AgentMemory


TEST_MEMORY_FILE = "data/test_agent_memory.json"

# Start with a clean test file
if os.path.exists(TEST_MEMORY_FILE):
    os.remove(TEST_MEMORY_FILE)


memory = AgentMemory(TEST_MEMORY_FILE)

action = {
    "application": "notepad",
    "action": "open"
}


# Test 1: Record successful execution
memory.record_event(
    action,
    status="success",
    recovery_attempts=1,
    details="Notepad opened successfully"
)

assert len(memory.get_history()) == 1

print("TEST 1 PASSED: Successful action recorded")


# Test 2: Record failed execution
memory.record_event(
    action,
    status="failed",
    recovery_attempts=2,
    details="Application launch failed"
)

assert len(memory.get_history()) == 2

print("TEST 2 PASSED: Failed action recorded")


# Test 3: Retrieve successful actions
successful_actions = memory.get_successful_actions()

assert len(successful_actions) == 1
assert successful_actions[0]["application"] == "notepad"

print("TEST 3 PASSED: Successful actions retrieved")


# Test 4: Reload memory from disk
reloaded_memory = AgentMemory(TEST_MEMORY_FILE)

assert len(reloaded_memory.get_history()) == 2

print("TEST 4 PASSED: Memory survives program reload")


# Test 5: Verify recovery information
history = reloaded_memory.get_history()

assert history[0]["recovery_attempts"] == 1
assert history[1]["recovery_attempts"] == 2

print("TEST 5 PASSED: Recovery information preserved")


# Remove temporary test data
os.remove(TEST_MEMORY_FILE)

print("\nALL AGENT MEMORY TESTS PASSED!")
