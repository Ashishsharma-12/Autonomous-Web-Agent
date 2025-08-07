from ..graph_state import GraphState
from WebAgent.utils.llm_client import gemini_llm_client

async def vision_node(state: GraphState) -> GraphState:
    """
    Processes visual and structural information from the browser environment
    to provide a refined observation for the LLM.
    """
    print("Executing VisionNode")

    # Ensure screenshot_path is available for multimodal LLM
    if not state.screenshot_path:
        state.observation = "VisionNode: No screenshot path available."
        state.captcha_detected = False
        return state

    prompt = f"""You are an expert vision agent. Analyze the provided screenshot, DOM content, and accessibility tree to summarize the current state of the web page.

User Task: {state.task}
Overall Plan: {state.plan}

DOM Content (partial): {state.dom_content[:1000] + '...' if state.dom_content else 'N/A'}
Accessibility Tree (partial): {state.accessibility_tree[:1000] + '...' if state.accessibility_tree else 'N/A'}

Based on the visual and structural information, provide a concise summary of the page content. Also, explicitly state if you detect a CAPTCHA on the page. Your response should be in the format:

SUMMARY: [Your summary of the page]
CAPTCHA_DETECTED: [True/False]
"""

    try:
        llm_output = await gemini_llm_client.generate_multimodal_content(
            prompt=prompt,
            image_path=state.screenshot_path,
            model="gemini-pro-vision"
        )
        state.llm_response = llm_output.strip()

        summary_line = ""
        captcha_line = ""

        for line in state.llm_response.split('\n'):
            if line.startswith("SUMMARY:"):
                summary_line = line[len("SUMMARY:"):].strip()
            elif line.startswith("CAPTCHA_DETECTED:"):
                captcha_line = line[len("CAPTCHA_DETECTED:"):].strip().lower()

        state.observation = f"Vision Summary: {summary_line}"
        state.captcha_detected = (captcha_line == "true")

    except Exception as e:
        state.error_message = f"Vision LLM call or parsing failed: {e}"
        state.is_task_complete = True

    print(f"Vision Observation: {state.observation}")
    print(f"Captcha Detected: {state.captcha_detected}")
    return state
