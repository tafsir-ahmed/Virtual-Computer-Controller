from src.agent.goal_manager import GoalManager


manager = GoalManager()

# Test 1: Calculator
result = manager.process_goal("Open Calculator")
assert result == {
    "application": "calculator",
    "action": "open"
}
print("TEST 1 PASSED: Calculator")

# Test 2: Notepad
result = manager.process_goal("Open Notepad")
assert result == {
    "application": "notepad",
    "action": "open"
}
print("TEST 2 PASSED: Notepad")

# Test 3: File Explorer
result = manager.process_goal("Open File Explorer")
assert result == {
    "application": "file_explorer",
    "action": "open"
}
print("TEST 3 PASSED: File Explorer")

# Test 4: Unknown command
result = manager.process_goal("Play music")
assert result is None
print("TEST 4 PASSED: Unknown command")

print("\nALL GOAL MANAGER TESTS PASSED!")