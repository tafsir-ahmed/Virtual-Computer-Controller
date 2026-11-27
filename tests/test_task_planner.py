from src.agent.task_planner import TaskPlanner


planner = TaskPlanner()

# Test 1: Calculator
goal = {
    "application": "calculator",
    "action": "open"
}

plan = planner.create_plan(goal)

assert len(plan) == 3
assert plan[0]["action"] == "check_application"
assert plan[1]["action"] == "launch_application"
assert plan[2]["action"] == "verify_application"

print("TEST 1 PASSED: Calculator plan")


# Test 2: Notepad
goal = {
    "application": "notepad",
    "action": "open"
}

plan = planner.create_plan(goal)

assert len(plan) == 3
assert all(
    step["application"] == "notepad"
    for step in plan
)

print("TEST 2 PASSED: Notepad plan")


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