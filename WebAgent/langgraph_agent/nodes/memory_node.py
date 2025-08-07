from ..graph_state import GraphState
from WebAgent.core.memory.ltm import ltm

async def memory_node(state: GraphState) -> GraphState:
    """
    Interacts with the Long Term Memory (LTM) system to store and retrieve relevant information.
    """
    print("Executing MemoryNode")

    # Store relevant information to LTM
    # This could be triggered by certain events or periodically.
    # For example, storing successful action sequences or key observations.
    try:
        if state.action_history and state.action_history[-1].get("outcome") == "success":
            await ltm.store_memory(f"Successful action: {state.action_history[-1]}", tags=["action", "success"])
            state.thought_process = (state.thought_process or "") + "\nStored successful action in memory."
    except Exception as e:
        print(f"Error storing memory: {e}")

    # Retrieve relevant information from LTM
    # This could be based on the current task, plan, or observation.
    try:
        query = f"Information relevant to task: {state.task} and current observation: {state.observation}"
        retrieved_memories = await ltm.retrieve_memory(query, top_k=1)
        if retrieved_memories:
            state.thought_process = (state.thought_process or "") + f"\nRetrieved memory: {retrieved_memories[0].content}"
        else:
            state.thought_process = (state.thought_process or "") + "\nNo relevant memories retrieved."
    except Exception as e:
        print(f"Error retrieving memory: {e}")

    state.thought_process = (state.thought_process or "") + "\nMemory accessed."
    print(f"MemoryNode finished. Thought process: {state.thought_process}")
    return state
