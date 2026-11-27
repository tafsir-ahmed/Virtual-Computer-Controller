from src.agent.task_executor import TaskExecutor


executor = TaskExecutor()


# Test 1: Launch Calculator
action = {
    "step": 2,
    "action": "launch_application",
    "application": "calculator"
}

result = executor.execute_action(action)

assert result is True
print("TEST 1 PASSED: Calculator launched")


# Test 2: Launch Notepad
action = {
    "step": 2,
    "action": "launch_application",
    "application": "notepad"
}

result = executor.execute_action(action)

assert result is True
print("TEST 2 PASSED: Notepad launched")


# Test 3: Launch File Explorer
action = {
    "step": 2,
    "action": "launch_application",
    "application": "file_explorer"
}

result = executor.execute_action(action)

assert result is True
print("TEST 3 PASSED: File Explorer launched")


# Test 4: Unknown application
action = {
    "step": 2,
    "action": "launch_application",
    "application": "unknown_app"
}

result = executor.execute_action(action)

assert result is False
print("TEST 4 PASSED: Unknown application rejected")


# Test 5: Unsupported action
action = {
    "step": 1,
    "action": "close_application",
    "application": "calculator"
}

result = executor.execute_action(action)

assert result is False
print("TEST 5 PASSED: Unsupported action rejected")


print("\nALL TASK EXECUTOR TESTS PASSED!")