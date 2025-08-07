from ..graph_state import GraphState
from WebAgent.core.web_driver import playwright_utils

async def initialize_agent_node(state: GraphState) -> GraphState:
    """
    Initializes the agent's state and sets up the environment.

    Args:
        state (GraphState): The state of the graph.

    Returns:
        GraphState: The updated state of the graph.

    """
    print("Executing InitializeAgentNode")

    # The 'task' attribute is expected to be set when the graph is first invoked.
    # For example: graph.invoke({"task": "Your task here"})

    # Initialize browser (e.g., Playwright)
    try:
        browser_instance = await playwright_utils.initialize_browser()
        # You might want to store the browser_instance in the state if nodes need direct access
        # state.browser_instance = browser_instance
        print("Browser initialized successfully.")
    except Exception as e:
        state.error_message = f"Browser initialization failed: {e}"
        state.is_task_complete = True # Mark task as failed
        return state

    state.thought_process = "Agent initialized. Ready to plan."
    state.is_task_complete = False # Ensure task is not marked complete at start
    state.needs_replan = False
    state.user_input_required = False
    state.captcha_detected = False
    state.current_step = 0
    state.action_history = []
    state.plan = []

    print(f"Initial task: {state.task}")
    return state
