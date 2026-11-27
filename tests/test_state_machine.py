
from src.controller.state_machine import StateMachine, AgentState


agent = StateMachine()


# ==================================================
# PART 1: ORIGINAL RULE-BASED FSM TESTS
# ==================================================

# Test 1: No hand
print("Test 1: No hand")
assert agent.update(
    hand_detected=False
) == AgentState.NO_HAND


# Test 2: Normal movement
print("Test 2: Normal movement")
assert agent.update(
    hand_detected=True
) == AgentState.MOVE


# Test 3: Left click
print("Test 3: Left click")
assert agent.update(
    hand_detected=True,
    is_pinching=True
) == AgentState.LEFT_CLICK


# Test 4: Drag
print("Test 4: Drag")
assert agent.update(
    hand_detected=True,
    mouse_button_down=True
) == AgentState.DRAG


# Test 5: Right click
print("Test 5: Right click")
assert agent.update(
    hand_detected=True,
    right_click_event=True
) == AgentState.RIGHT_CLICK


# Test 6: Scroll
print("Test 6: Scroll")
assert agent.update(
    hand_detected=True,
    scroll_active=True
) == AgentState.SCROLL


# Test 7: Pause
print("Test 7: Pause")
assert agent.update(
    hand_detected=True,
    is_paused=True
) == AgentState.PAUSED


# Test 8: Emergency stop
print("Test 8: Emergency stop")
assert agent.emergency_stop() == AgentState.EMERGENCY_STOP


print("\nOriginal FSM tests passed!")


# ==================================================
# PART 2: ML-BASED FSM TESTS
# ==================================================

# Create a new FSM because the previous one is in emergency stop
ml_agent = StateMachine()


# Test 9: ML predicts MOVE
print("\nTest 9: ML predicts MOVE")
assert ml_agent.update(
    hand_detected=True,
    predicted_gesture="MOVE"
) == AgentState.MOVE


# Test 10: ML predicts LEFT_CLICK
print("Test 10: ML predicts LEFT_CLICK")
assert ml_agent.update(
    hand_detected=True,
    predicted_gesture="LEFT_CLICK"
) == AgentState.LEFT_CLICK


# Test 11: ML predicts RIGHT_CLICK
print("Test 11: ML predicts RIGHT_CLICK")
assert ml_agent.update(
    hand_detected=True,
    predicted_gesture="RIGHT_CLICK"
) == AgentState.RIGHT_CLICK


# Test 12: ML predicts SCROLL
print("Test 12: ML predicts SCROLL")
assert ml_agent.update(
    hand_detected=True,
    predicted_gesture="SCROLL"
) == AgentState.SCROLL


# Test 13: ML predicts PAUSE
print("Test 13: ML predicts PAUSE")
assert ml_agent.update(
    hand_detected=True,
    predicted_gesture="PAUSE"
) == AgentState.PAUSED


# Test 14: ML LEFT_CLICK with held mouse becomes DRAG
print("Test 14: ML LEFT_CLICK with held mouse")
assert ml_agent.update(
    hand_detected=True,
    predicted_gesture="LEFT_CLICK",
    mouse_button_down=True
) == AgentState.DRAG


# Test 15: No hand overrides ML prediction
print("Test 15: No hand overrides ML prediction")
assert ml_agent.update(
    hand_detected=False,
    predicted_gesture="MOVE"
) == AgentState.NO_HAND


# Test 16: Emergency stop overrides ML prediction
print("Test 16: Emergency stop overrides ML prediction")
ml_agent.emergency_stop()

assert ml_agent.update(
    hand_detected=True,
    predicted_gesture="MOVE"
) == AgentState.EMERGENCY_STOP


print("\n========================================")
print("ALL 16 FSM TESTS PASSED!")
print("========================================")
