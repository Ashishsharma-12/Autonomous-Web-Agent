from ..graph_state import GraphState
from WebAgent.core.web_driver import playwright_utils

async def end_node(state: GraphState) -> GraphState:
    """
    Marks the completion of the task, either successfully or with failure.
    Cleans up browser resources.
    """
    print("Executing EndNode")

    if state.is_task_complete:
        if state.error_message:
            print(f"Task finished with ERROR: {state.error_message}")
        else:
            print("Task completed SUCCESSFULLY!")
    else:
        print("Task ended without explicit completion or failure flag.")

    # Clean up browser resources
    try:
        # If browser_instance was stored in state, pass it here.
        # Otherwise, playwright_utils.close_browser() might close a global instance.
        await playwright_utils.close_browser()
        print("Browser closed successfully.")
    except Exception as e:
        print(f"Error closing browser: {e}")

    print("EndNode finished.")
    return state # Or simply return None if this is truly the end and no further state is needed
