from src.agent.decision_engine import DecisionEngine


engine = DecisionEngine()

plan = [
    {
        "step": 1,
        "action": "check_application",
        "application": "calculator"
    },
    {
        "step": 2,
        "action": "launch_application",
        "application": "calculator"
    },
    {
        "step": 3,
        "action": "verify_application",
        "application": "calculator"
    }
]


# Test 1: First action
action = engine.get_next_action(plan, [])

assert action["step"] == 1
print("TEST 1 PASSED: First action")


# Test 2: Second action
action = engine.get_next_action(plan, [1])

assert action["step"] == 2
print("TEST 2 PASSED: Second action")


# Test 3: Third action
action = engine.get_next_action(plan, [1, 2])

assert action["step"] == 3
print("TEST 3 PASSED: Third action")


# Test 4: All actions completed
action = engine.get_next_action(plan, [1, 2, 3])

assert action is None
print("TEST 4 PASSED: All actions completed")


# Test 5: Empty plan
action = engine.get_next_action([], [])

assert action is None
print("TEST 5 PASSED: Empty plan")


print("\nALL DECISION ENGINE TESTS PASSED!")