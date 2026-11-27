
from src.agent.verifier import Verifier
from src.agent.computer_observer import ComputerObserver


verifier = Verifier()
observer = ComputerObserver()

# Test 1: Verify Notepad is running
result = verifier.verify_application_opened("notepad", observer)

assert result is True

print("TEST 1 PASSED: Notepad verification successful")


# Test 2: Verify an unknown application
result = verifier.verify_application_opened("unknown_app", observer)

assert result is False

print("TEST 2 PASSED: Unknown application verification failed correctly")


print("\nALL VERIFIER TESTS PASSED!")
