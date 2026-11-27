
from src.agent.task_executor import TaskExecutor
from src.agent.recovery_manager import RecoveryManager


executor = TaskExecutor()
recovery = RecoveryManager(max_retries=2)

# Deliberately use an unsupported application
action = {
    "action": "launch_application",
    "application": "unknown_application"
}


# First execution attempt
print("\nAttempt 1:")
result = executor.execute_action(action)

assert result is False
print("TEST 1 PASSED: Invalid application rejected")

# Recovery attempt 1
retry = recovery.should_retry(action)

assert retry is True
print("TEST 2 PASSED: First recovery allowed")

# Second execution attempt
print("\nAttempt 2:")
result = executor.execute_action(action)

assert result is False

# Recovery attempt 2
retry = recovery.should_retry(action)

assert retry is True
print("TEST 3 PASSED: Second recovery allowed")

# Third execution attempt
print("\nAttempt 3:")
result = executor.execute_action(action)

assert result is False

# No more recovery attempts
retry = recovery.should_retry(action)

assert retry is False
print("TEST 4 PASSED: Recovery limit enforced")

print("\nALL RECOVERY FAILURE TESTS PASSED!")
