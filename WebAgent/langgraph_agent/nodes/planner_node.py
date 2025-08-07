from ..graph_state import GraphState
from WebAgent.utils.llm_client import gemini_llm_client
import asyncio


async def planner_node(state: GraphState) -> GraphState:
    """
    Generates or refines a high-level plan to achieve the task using a Gemini LLM.

    Args:
        state (GraphState): The state of the graph.

    Returns:
        GraphState: The updated state of the graph.

    """
    print("Executing PlannerNode")

    # Construct the prompt for the Gemini LLM
    prompt = f"""You are an expert web automation planner. Your goal is to create a detailed, step-by-step plan to achieve the user's task.

                User Task: {state.task}

                Current URL: {state.current_url if state.current_url else 'N/A'}
                DOM Content (partial, if available): {state.dom_content[:500] + '...' if state.dom_content else 'N/A'}
                Accessibility Tree (partial, if available): {state.accessibility_tree[:500] + '...' if state.accessibility_tree else 'N/A'}
                Action History: {state.action_history}
                Thought Process so far: {state.thought_process if state.thought_process else 'None'}

                Based on the above information, provide a clear, actionable plan as a numbered list of steps. Each step should be a high-level action. 
                If a plan already exists, refine it based on the current observation. If the task seems complete or impossible, state that.

                Example Plan:
                1. Navigate to the login page.
                2. Enter username and password.
                3. Click the login button.
                4. Verify successful login.
            """

    try:
        llm_output = asyncio.run(gemini_llm_client.generate_response(prompt, model="gemini-2.5-pro"))
        state.llm_response = llm_output

        # Parse the LLM's response into a list of plan steps
        plan_steps = [step.strip() for step in llm_output.split('\n') if step.strip() and step.strip()[0].isdigit()]
        state.plan = plan_steps
        state.thought_process = f"Planner LLM generated a plan: {llm_output}"

        if "task seems complete" in llm_output.lower():
            state.is_task_complete = True
        elif "task seems impossible" in llm_output.lower():
            state.error_message = "Task deemed impossible by planner."
            state.is_task_complete = True

    except Exception as e:
        state.error_message = f"Planner LLM call failed: {e}"
        state.is_task_complete = True # Mark task as failed if planner fails

    print(f"Current Plan: {state.plan}")
    return state
