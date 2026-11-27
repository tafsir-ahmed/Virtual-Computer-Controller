
from src.agent.task_planner import TaskPlanner


planner = TaskPlanner()


# Test 1: Application is not running
goal = {
    "application": "calculator",
    "action": "open"
}

plan = planner.create_plan(goal, application_running=False)

assert len(plan) == 2
assert plan[0]["action"] == "launch_application"
assert plan[1]["action"] == "verify_application"
assert plan[0]["step"] == 1
assert plan[1]["step"] == 2

print("TEST 1 PASSED: Launch and verify plan")


# Test 2: Application is already running
goal = {
    "application": "notepad",
    "action": "open"
}

plan = planner.create_plan(goal, application_running=True)

assert len(plan) == 1
assert plan[0]["action"] == "verify_application"
assert plan[0]["application"] == "notepad"

print("TEST 2 PASSED: Verify-only plan")


# Test 3: Empty goal
plan = planner.create_plan(None)

assert plan is None

print("TEST 3 PASSED: Empty goal")


# Test 4: Unsupported action
goal = {
    "application": "calculator",
    "action": "close"
}

plan = planner.create_plan(goal)

assert plan is None

print("TEST 4 PASSED: Unsupported action")


print("\nALL TASK PLANNER TESTS PASSED!")
