
from src.agent.recovery_manager import RecoveryManager


recovery = RecoveryManager(max_retries=2)

action = {
    "action": "launch_application",
    "application": "unknown_application"
}


# Test 1: Temporary failure allows retry
result = recovery.should_retry(action, "temporary")

assert result is True

print("TEST 1 PASSED: Temporary failure allows retry")


# Test 2: Verification failure allows retry
result = recovery.should_retry(action, "verification")

assert result is True

print("TEST 2 PASSED: Verification failure allows retry")


# Test 3: Permanent failure stops immediately
result = recovery.should_retry(action, "permanent")

assert result is False

print("TEST 3 PASSED: Permanent failure stops recovery")


# Test 4: Unknown failure category is rejected
try:
    recovery.should_retry(action, "unknown")
except ValueError:
    print("TEST 4 PASSED: Unknown failure category rejected")
else:
    raise AssertionError("Unknown failure category was accepted")


print("\nALL RECOVERY CLASSIFICATION TESTS PASSED!")
