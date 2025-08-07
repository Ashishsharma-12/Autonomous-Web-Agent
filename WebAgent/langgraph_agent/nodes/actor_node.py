from ..graph_state import GraphState
from WebAgent.utils.llm_client import gemini_llm_client
import asyncio


async def actor_node(state: GraphState) -> GraphState:
    """
    Decides the next specific browser action based on the current plan and observation,
    using a Gemini LLM.

    Args:
        state (GraphState): The state of the graph.

    Returns:
        GraphState: The updated state of the graph.

    """
    print("Executing ActorNode")

    current_plan_step = state.plan[state.current_step] if state.plan and state.current_step < len(state.plan) else "No specific plan step."

    prompt = f"""You are an expert web automation actor. Your goal is to determine the single best next browser action to take to achieve the current step of the plan.

                User Task: {state.task}
                Overall Plan: {state.plan}
                Current Plan Step: {current_plan_step}

                Current URL: {state.current_url if state.current_url else 'N/A'}
                DOM Content (partial, if available): {state.dom_content[:1000] + '...' if state.dom_content else 'N/A'}
                Accessibility Tree (partial, if available): {state.accessibility_tree[:1000] + '...' if state.accessibility_tree else 'N/A'}
                Latest Observation: {state.observation if state.observation else 'None'}
                Action History: {state.action_history}
                Thought Process so far: {state.thought_process if state.thought_process else 'None'}

                Based on the above information, propose the single best next action. The action should be in the format: ACTION_TYPE:PARAM1:PARAM2:...

                Supported ACTION_TYPEs and their parameters:
                - NAVIGATE:URL (e.g., NAVIGATE:https://www.example.com)
                - CLICK:SELECTOR (e.g., CLICK:#submitButton or CLICK:xpath=//button[text()='Login'])
                - TYPE:SELECTOR:VALUE (e.g., TYPE:#usernameField:myusername or TYPE:name=password:mypassword)
                - WAIT:SECONDS (e.g., WAIT:5)
                - SCROLL:DIRECTION (e.g., SCROLL:down or SCROLL:up)
                - EXTRACT:SELECTOR (e.g., EXTRACT:#resultText)
                - DONE:MESSAGE (Use this if the current plan step is clearly completed and no further action is needed for this step.)

                Provide only the action string. Do not include any other text or explanation.
            """

    try:
        llm_output = asyncio.run(gemini_llm_client.generate_response(prompt, model="gemini-2.5-pro"))
        state.llm_response = llm_output.strip()

        # Parse the LLM's response
        parts = state.llm_response.split(':', 1) # Split only on the first colon
        action_type = parts[0].upper()
        action_params = parts[1] if len(parts) > 1 else ""

        state.action = {"type": action_type, "params": action_params}
        state.thought_process = f"Actor LLM proposed action: {state.llm_response}"

        if action_type == "DONE":
            state.current_step += 1 # Move to next plan step
            state.thought_process += f"\nMarking current plan step as done: {action_params}"

    except Exception as e:
        state.error_message = f"Actor LLM call or parsing failed: {e}"
        state.is_task_complete = True # Mark task as failed if actor fails

    print(f"Proposed Action: {state.action}")
    return state
