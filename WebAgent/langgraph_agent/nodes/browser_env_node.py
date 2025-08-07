from ..graph_state import GraphState
from WebAgent.core.web_driver import playwright_utils
from WebAgent.core.skills import skills

async def browser_env_node(state: GraphState) -> GraphState:
    """
    Executes the browser action determined by the ActorNode.
    Wraps existing Playwright interactions and skill functions.

    Args:
        state (GraphState): The state of the graph.

    Returns:
        GraphState: The updated state of the graph.
    """
    print("Executing BrowserEnvNode")

    if not state.action:
        state.error_message = "No action provided to BrowserEnvNode."
        state.is_task_complete = True
        return state

    action_type = state.action.get("type")
    action_params = state.action.get("params", "")
    action_outcome = "failed"

    try:
        if action_type == "NAVIGATE":
            print(f"BrowserEnv: Navigating to {action_params}")
            await playwright_utils.navigate(action_params)
            state.current_url = action_params
            state.observation = f"Navigated to {action_params}"
            action_outcome = "success"
        elif action_type == "CLICK":
            print(f"BrowserEnv: Clicking element with selector {action_params}")
            await skills.click_element(action_params)
            state.observation = f"Clicked element {action_params}"
            action_outcome = "success"
        elif action_type == "TYPE":
            selector, value = action_params.split(':', 1)
            print(f"BrowserEnv: Typing \"{value}\" into {selector}")
            await skills.type_text(selector, value)
            state.observation = f"Typed into {selector}"
            action_outcome = "success"
        elif action_type == "WAIT":
            seconds = float(action_params)
            print(f"BrowserEnv: Waiting for {seconds} seconds")
            await skills.wait(seconds)
            state.observation = f"Waited for {seconds} seconds"
            action_outcome = "success"
        elif action_type == "SCROLL":
            print(f"BrowserEnv: Scrolling {action_params}")
            await skills.scroll_page(action_params)
            state.observation = f"Scrolled {action_params}"
            action_outcome = "success"
        elif action_type == "EXTRACT":
            print(f"BrowserEnv: Extracting content from {action_params}")
            extracted_content = await skills.extract_content(action_params)
            # state.extracted_data = extracted_content # Add a new field to GraphState if needed
            state.observation = f"Extracted content from {action_params}: {extracted_content}"
            action_outcome = "success"
        elif action_type == "DONE":
            print("BrowserEnv: Action was DONE, no browser interaction needed.")
            state.observation = "Previous step completed, no browser action taken."
            action_outcome = "success"
        else:
            state.error_message = f"Unknown action type: {action_type}"
            state.is_task_complete = True

        # After any action, update DOM, accessibility tree, and screenshot
        state.current_url = await playwright_utils.get_current_url()
        state.dom_content = await playwright_utils.get_dom_content()
        state.accessibility_tree = await playwright_utils.get_accessibility_tree()
        state.screenshot_path = await playwright_utils.take_screenshot()

    except Exception as e:
        state.error_message = f"Browser action failed for {action_type}: {e}"
        state.is_task_complete = True
        action_outcome = "error"

    state.action_history.append({"type": action_type, "params": action_params, "outcome": action_outcome})
    print(f"BrowserEnvNode finished. Observation: {state.observation}")
    return state
