from typing import List, Dict, Optional
from pydantic import BaseModel

class GraphState(BaseModel):
    """
    Represents the state of the AgentQ agent within the LangGraph framework.
    This state encapsulates all necessary information that needs to be passed
    between nodes in the graph.

    """
    task: str
    current_url: Optional[str] = None
    dom_content: Optional[str] = None
    accessibility_tree: Optional[str] = None
    memory_required: Optional[str] = None
    screenshot_path: Optional[str] = None
    action: Optional[Dict] = None
    action_history: List[Dict] = []
    thought_process: Optional[str] = None
    plan: List[str] = []
    current_step: int = 0
    observation: Optional[str] = None
    llm_response: Optional[str] = None
    error_message: Optional[str] = None
    is_task_complete: bool = False
    needs_replan: bool = False
    user_input_required: bool = False
    captcha_detected: bool = False
    reward: Optional[float] = None
    user_input_value: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True