
from src.agent.recovery_manager import RecoveryManager


recovery = RecoveryManager(max_retries=2)

action = {
    "action": "launch_application",
    "application": "notepad"
}


# Test 1: First retry allowed
result = recovery.should_retry(action)

assert result is True

print("TEST 1 PASSED: First retry allowed")


# Test 2: Second retry allowed
result = recovery.should_retry(action)

assert result is True

print("TEST 2 PASSED: Second retry allowed")


# Test 3: Third retry rejected
result = recovery.should_retry(action)

assert result is False

print("TEST 3 PASSED: Maximum retry limit enforced")


# Test 4: Reset retry counter
recovery.reset(action)

result = recovery.should_retry(action)

assert result is True

print("TEST 4 PASSED: Retry counter reset")


print("\nALL RECOVERY MANAGER TESTS PASSED!")
