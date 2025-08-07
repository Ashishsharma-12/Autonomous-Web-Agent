from ..graph_state import GraphState
from WebAgent.core.web_driver import playwright_utils # Assuming playwright_utils is needed for typing
from WebAgent.core.agent.captcha_agent import captcha_agent

async def captcha_solver_node(state: GraphState) -> GraphState:
    """
    Detects and attempts to solve captchas.
    """
    print("Executing CaptchaSolverNode")

    if not state.captcha_detected:
        print("CaptchaSolverNode: No captcha detected, skipping.")
        state.observation = "No captcha detected."
        return state

    print("CaptchaSolverNode: Captcha detected, attempting to solve...")
    action_outcome = "failed"
    solution = None

    try:
        # This is highly complex and would involve:
        # 1. Sending the screenshot_path or relevant image data to a service (e.g., 2Captcha, Anti-Captcha)
        # 2. Waiting for the solution.
        # 3. Potentially interacting with the browser to input the solution.

        solution = await captcha_agent.solve_captcha(state.screenshot_path, state.current_url)
        if solution:
            await playwright_utils.type_text("captcha_input_selector", solution) # Assuming a selector for captcha input
            action_outcome = "success"
            state.captcha_detected = False # Captcha is now solved
            state.observation = "Captcha solved successfully."
        else:
            action_outcome = "failed"
            state.observation = "Captcha solving attempt failed."

    except Exception as e:
        state.error_message = f"Captcha solving failed: {e}"
        state.observation = f"Captcha solving failed: {e}"
        action_outcome = "error"
        state.is_task_complete = True # Consider task failed if captcha cannot be solved

    state.action_history.append({"type": "solve_captcha", "outcome": action_outcome, "solution": solution})
    print(f"CaptchaSolverNode finished. Observation: {state.observation}")
    return state
