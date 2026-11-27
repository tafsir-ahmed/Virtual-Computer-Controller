from src.agent.computer_observer import ComputerObserver


observer = ComputerObserver()


# Test 1: Notepad is running
result = observer.is_application_running("notepad")

print("Notepad running:", result)

assert result is True

print("TEST 1 PASSED: Notepad detected")


# Test 2: Calculator is running
result = observer.is_application_running("calculator")

print("Calculator running:", result)

assert result is True

print("TEST 2 PASSED: Calculator detected")


# Test 3: Unknown application
result = observer.is_application_running("unknown_app")

assert result is False

print("TEST 3 PASSED: Unknown application rejected")


print("\nALL COMPUTER OBSERVER TESTS PASSED!")