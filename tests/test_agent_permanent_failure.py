
from src.agent.task_executor import TaskExecutor
from src.agent.recovery_manager import RecoveryManager


executor = TaskExecutor()
recovery = RecoveryManager(max_retries=2)


# Define an unsupported application
action = {
    "action": "launch_application",
    "application": "unknown_application"
}


print("\nAttempting to launch unsupported application...")

result = executor.execute_action(action)


# Classify the failure
if not result:

    if action["application"] not in executor.applications:
        failure_type = "permanent"
    else:
        failure_type = "temporary"

    print("\nFailure type:", failure_type)

    retry = recovery.should_retry(action, failure_type)

    assert retry is False

    print("TEST 1 PASSED: Permanent failure stopped immediately")


# Confirm no retry counter was created
assert recovery.retry_counts == {}

print("TEST 2 PASSED: No unnecessary retry was recorded")

print("\nALL AGENT PERMANENT FAILURE TESTS PASSED!")
