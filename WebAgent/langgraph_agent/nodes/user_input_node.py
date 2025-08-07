from ..graph_state import GraphState

async def user_input_node(query: str, state: GraphState) -> GraphState:
    """
    Pauses execution and prompts the user for input when necessary.
    """
    print("Executing UserInputNode")

    state.user_input_required = True
    state.observation = "User input required. Please provide input to proceed."
    state.thought_process = (state.thought_process or "") + "\nWaiting for user input."

    print("\n--- USER INPUT REQUIRED ---")
    print(f"Reason: {state.observation}")
    print("---------------------------")

    # In a real application, the graph execution would pause here.
    # The user would provide input, and then the graph would be resumed
    # with the state updated to include the user's input.

    # WARNING: input() is a blocking call. In a true async application,
    # you would typically use a non-blocking method for user input,
    # or run this in a separate thread (e.g., asyncio.to_thread).
    user_provided_input = query

    state.user_input_required = False # Input received
    state.observation = f"User input received: {user_provided_input}"
    state.task = user_provided_input # Update task with user input
    state.thought_process = (state.thought_process or "") + f"\nUser provided input: {user_provided_input}"
    state.user_input_value = user_provided_input # Store the actual user input

    print(f"UserInputNode finished. Observation: {state.observation}")
    return state
