from ..graph_state import GraphState
from WebAgent.utils.llm_client import gemini_llm_client
import asyncio
async def critic_node(state: GraphState) -> GraphState:
    """
    Evaluates the ActorNode's proposed action or the outcome of a BrowserEnvNode action,
    using a Gemini LLM.

    Args:
        state (GraphState): The state of the graph.

    Returns:
        GraphState: The updated state of the graph.
    """
    print("Executing CriticNode")

    proposed_action_str = f"{state.action['type']}:{state.action['params']}" if state.action else "No action proposed."

    prompt = f"""You are an expert web automation critic. Your goal is to evaluate the proposed action or the outcome of the last action.

                User Task: {state.task}
                Overall Plan: {state.plan}

                Current URL: {state.current_url if state.current_url else 'N/A'}
                DOM Content (partial, if available): {state.dom_content[:1000] + '...' if state.dom_content else 'N/A'}
                Accessibility Tree (partial, if available): {state.accessibility_tree[:1000] + '...' if state.accessibility_tree else 'N/A'}
                Latest Observation: {state.observation if state.observation else 'None'}
                Proposed Action: {proposed_action_str}
                Action History: {state.action_history}
                Thought Process so far: {state.thought_process if state.thought_process else 'None'}

                Based on the above information, evaluate the proposed action or the current state. Decide whether to:
                - PROCEED: The action is valid, safe, and moves towards the goal. (Output: PROCEED)
                - REPLAN: The action is invalid, unsafe, or the context has changed significantly, requiring a new plan. (Output: REPLAN:Reason for replan)
                - FAIL: The task cannot proceed, or the goal is impossible to achieve. (Output: FAIL:Reason for failure)

                Provide only one of these keywords, followed by a colon and a brief reason if applicable. Do not include any other text or explanation.
            """

    try:
        llm_output = asyncio.run(gemini_llm_client.generate_response(prompt, model="gemini-2.5-pro"))
        state.llm_response = llm_output.strip().upper()

        if state.llm_response.startswith("PROCEED"):
            state.needs_replan = False
            state.is_task_complete = False
            state.thought_process = f"Critic approved action: {state.llm_response}"
        elif state.llm_response.startswith("REPLAN"):
            state.needs_replan = True
            state.is_task_complete = False
            state.thought_process = f"Critic requested replan: {state.llm_response}"
        elif state.llm_response.startswith("FAIL"):
            state.is_task_complete = True
            state.error_message = state.llm_response.split(':', 1)[1] if ':' in state.llm_response else "Task failed as per critic."
            state.thought_process = f"Critic failed task: {state.llm_response}"
        else:
            state.error_message = "Critic returned unparseable response."
            state.is_task_complete = True
            state.thought_process = f"Critic returned unparseable response: {state.llm_response}"

    except Exception as e:
        state.error_message = f"Critic LLM call or parsing failed: {e}"
        state.is_task_complete = True # Mark task as failed if critic fails

    print(f"Critic Decision: {state.thought_process}")
    return state
