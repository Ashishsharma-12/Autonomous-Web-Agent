# Plan to Recreate AgentQ with LangGraph and Gemini Models

## 1. Introduction

This document outlines a detailed plan to refactor the existing AgentQ project, a web automation agent, to utilize the `langgraph` framework for orchestrating its decision-making and execution flow. The plan also specifies the use of Gemini models for all Large Language Model (LLM) interactions.

## 2. Core Concepts & Architecture

### 2.1 LangGraph State Management (`GraphState`)

The central component of our `langgraph` implementation will be a `GraphState` class (likely a Pydantic model for validation and serialization). This state will encapsulate all necessary information that needs to be passed between nodes in the graph. It will be the single source of truth for the agent's current context.

**Proposed `GraphState` Attributes:**

*   `task: str`: The initial user-provided task or goal.
*   `current_url: str`: The URL of the currently active browser page.
*   `dom_content: str`: The full HTML content of the current page (or a simplified representation).
*   `accessibility_tree: str`: A detailed accessibility tree of the current page, crucial for precise element interaction.
*   `screenshot_path: str`: Path to the latest screenshot image file.
*   `action_history: List[Dict]`: A chronological list of actions taken by the agent, including action type, parameters, and outcome.
*   `thought_process: str`: The agent's internal monologue, reasoning, and decision-making steps.
*   `plan: List[str]`: The current high-level plan or sub-goals derived from the main task.
*   `current_step: int`: Index of the current step in the `plan`.
*   `observation: str`: The latest observation or feedback from the environment after an action.
*   `llm_response: str`: The raw response from the LLM for the last query.
*   `error_message: Optional[str]`: Any error encountered during execution.
*   `is_task_complete: bool`: Flag indicating if the overall task is finished.
*   `needs_replan: bool`: Flag indicating if the agent needs to re-evaluate its plan.
*   `user_input_required: bool`: Flag indicating if the agent is waiting for user input.
*   `captcha_detected: bool`: Flag indicating if a captcha needs to be solved.
*   `reward: Optional[float]`: (For potential future RL integration) Reward signal.

### 2.2 LangGraph Nodes

Each significant logical component or decision point of the AgentQ system will be represented as a `langgraph` node. These nodes will take the `GraphState` as input, perform their specific function, and return an updated `GraphState`.

**Proposed Nodes:**

1.  **`InitializeAgentNode`**: (Entry Point)
    *   **Functionality**: Sets up the initial `GraphState` based on the user's task. Initializes the browser.
    *   **Inputs**: `task` (from user).
    *   **Outputs**: Initialized `GraphState`.
    *   **Transitions**: To `PlannerNode`.

2.  **`PlannerNode`** (`agentq/core/agent/planner_agent.py`)
    *   **Functionality**: Takes the `task` and current `observation` (if any) and generates/refines a high-level plan (sequence of steps) to achieve the task. Uses Gemini LLM.
    *   **Inputs**: `GraphState` (specifically `task`, `current_url`, `dom_content`, `accessibility_tree`, `action_history`, `thought_process`).
    *   **Outputs**: Updated `GraphState` with `plan` and `thought_process`.
    *   **Transitions**: To `MCTSDecisionNode` or `ActorNode` (if MCTS is not used for this step).

3.  **`MCTSDecisionNode`** (`agentq/core/mcts/browser_mcts.py`)
    *   **Functionality**: Integrates the Monte Carlo Tree Search logic. This node will explore potential action sequences, using the `ActorNode` and `CriticNode` internally, to select the most promising next action.
    *   **Inputs**: `GraphState`.
    *   **Outputs**: Updated `GraphState` with the chosen next action and `thought_process`.
    *   **Transitions**: To `ActorNode`.

4.  **`ActorNode`** (`agentq/core/agent/agentq_actor.py`)
    *   **Functionality**: Based on the `plan`, `observation`, `accessibility_tree`, and `thought_process`, this node decides the next specific browser action (e.g., `click_using_selector`, `enter_text_using_selector`, `open_url`). Uses Gemini LLM.
    *   **Inputs**: `GraphState`.
    *   **Outputs**: Updated `GraphState` with the proposed `action` (type and parameters) and `thought_process`.
    *   **Transitions**: To `CriticNode`.

5.  **`CriticNode`** (`agentq/core/agent/agentq_critic.py`)
    *   **Functionality**: Evaluates the `ActorNode`'s proposed action or the outcome of a `BrowserEnvNode` action. Assesses if the action is valid, safe, and moves towards the goal. Uses Gemini LLM.
    *   **Inputs**: `GraphState`.
    *   **Outputs**: Updated `GraphState` with `thought_process` and a decision on whether to proceed with the action or re-plan.
    *   **Transitions**: Conditional: To `BrowserEnvNode` (if action approved), or back to `PlannerNode` (if re-plan needed), or to `EndNode` (if task deemed impossible/failed).

6.  **`BrowserEnvNode`** (`agentq/core/web_driver/playwright.py` and `agentq/core/skills/*.py`)
    *   **Functionality**: Executes the browser action determined by the `ActorNode`. This node will wrap the existing Playwright interactions and skill functions.
    *   **Inputs**: `GraphState` (specifically `action` and its parameters).
    *   **Outputs**: Updated `GraphState` with new `current_url`, `dom_content`, `accessibility_tree`, `screenshot_path`, `observation`, and `action_history`.
    *   **Transitions**: To `VisionNode`.

7.  **`VisionNode`** (`agentq/core/agent/vision_agent.py`)
    *   **Functionality**: Processes the `screenshot_path`, `dom_content`, and `accessibility_tree` to extract relevant visual and structural information. This might involve OCR, object detection, or summarizing the page content for the LLM. Uses Gemini LLM (potentially multimodal capabilities).
    *   **Inputs**: `GraphState`.
    *   **Outputs**: Updated `GraphState` with refined `observation`.
    *   **Transitions**: To `MCTSDecisionNode` or `PlannerNode` (if significant change detected requiring re-planning), or `EndNode` (if task completion criteria met).

8.  **`CaptchaSolverNode`** (`agentq/core/agent/captcha_agent.py`)
    *   **Functionality**: Detects and attempts to solve captchas. This node would be conditionally triggered.
    *   **Inputs**: `GraphState` (specifically `screenshot_path`, `dom_content`).
    *   **Outputs**: Updated `GraphState` with `observation` (captcha solved/failed) and `action_history`.
    *   **Transitions**: To `BrowserEnvNode` (if solved, to re-attempt original action) or `PlannerNode` (if failed, to re-plan).

9.  **`MemoryNode`** (`agentq/core/memory/ltm.py`)
    *   **Functionality**: Interacts with the Long Term Memory (LTM) system to store and retrieve relevant information (e.g., successful past actions, learned patterns, user preferences).
    *   **Inputs**: `GraphState`.
    *   **Outputs**: Updated `GraphState` (e.g., with retrieved memories influencing `thought_process`).
    *   **Transitions**: Can be called from various nodes (e.g., `PlannerNode`, `ActorNode`) as a sub-process or a dedicated node in the graph.

10. **`UserInputNode`** (`agentq/core/skills/get_user_input.py`)
    *   **Functionality**: Pauses execution and prompts the user for input when necessary (e.g., for clarification, multi-factor authentication).
    *   **Inputs**: `GraphState`.
    *   **Outputs**: Updated `GraphState` with user input.
    *   **Transitions**: To `PlannerNode` or `ActorNode` based on the context of the user input.

11. **`EndNode`**: (Exit Point)
    *   **Functionality**: Marks the completion of the task, either successfully or with failure. Cleans up browser resources.
    *   **Inputs**: `GraphState`.
    *   **Outputs**: Final `GraphState`.

### 2.3 LangGraph Edges (Flow Control)

Edges define the transitions between nodes. Many will be conditional based on the `GraphState`.

**Key Transitions:**

*   `InitializeAgentNode` -> `PlannerNode`
*   `PlannerNode` -> `MCTSDecisionNode` (or directly to `ActorNode` if MCTS is skipped for simplicity in some cases)
*   `MCTSDecisionNode` -> `ActorNode`
*   `ActorNode` -> `CriticNode`
*   `CriticNode`:
    *   If action approved: -> `BrowserEnvNode`
    *   If re-plan needed: -> `PlannerNode`
    *   If task failed/impossible: -> `EndNode`
*   `BrowserEnvNode` -> `VisionNode`
*   `VisionNode`:
    *   If captcha detected: -> `CaptchaSolverNode`
    *   If task complete: -> `EndNode`
    *   Else: -> `MCTSDecisionNode` (for next action) or `PlannerNode` (if significant change requires re-planning)
*   `CaptchaSolverNode`:
    *   If solved: -> `BrowserEnvNode` (to re-attempt original action)
    *   If failed: -> `PlannerNode` (to re-plan)
*   `UserInputNode` -> `PlannerNode` or `ActorNode` (depending on context)
*   `MemoryNode`: Can be called as a sub-process from various nodes or as a dedicated node in the graph, with transitions back to the calling node or the next logical step.

## 3. Implementation Steps

### 3.1 Setup & Dependencies

1.  **Install `langgraph`**: Add `langgraph` to `pyproject.toml`.
2.  **Gemini Integration**: Ensure `litellm` or direct `google-generativeai` library is configured to use Gemini models. Update LLM calls in existing agent components to use Gemini.
3.  **Project Structure**: Create a new `agentq/langgraph_agent/` directory to house the new `langgraph` specific code.

### 3.2 Define `GraphState`

1.  Create `agentq/langgraph_agent/graph_state.py` with the `GraphState` Pydantic model.

### 3.3 Implement Nodes

For each proposed node:

1.  Create a new Python file (e.g., `agentq/langgraph_agent/nodes/planner_node.py`).
2.  Define a function that takes `GraphState` as input and returns an updated `GraphState`.
3.  Migrate relevant logic from existing `agentq/core/agent/` and `agentq/core/skills/` modules into these node functions.
4.  Ensure all LLM calls within nodes use Gemini models.
5.  For `BrowserEnvNode`, wrap existing Playwright and skill functions to update the `GraphState` correctly.

### 3.4 Construct the LangGraph

1.  Create `agentq/langgraph_agent/graph.py`.
2.  Import all defined nodes.
3.  Initialize `StateGraph(GraphState)`.
4.  Add each node to the graph using `graph.add_node()`.
5.  Define the entry point using `graph.set_entry_point()`.
6.  Define the exit point using `graph.set_finish_point()`.
7.  Add edges using `graph.add_edge()` for unconditional transitions.
8.  Add conditional edges using `graph.add_conditional_edges()` for dynamic transitions based on `GraphState` attributes (e.g., `is_task_complete`, `needs_replan`, `captcha_detected`).
9.  Compile the graph using `graph.compile()`.

### 3.5 Integrate Existing Functionality

*   **Skills**: Modify existing skill functions (`agentq/core/skills/*.py`) to be callable by the `BrowserEnvNode` and update the `GraphState` with their outcomes.
*   **Web Driver**: Ensure `agentq/core/web_driver/playwright.py` methods are integrated into `BrowserEnvNode`.
*   **MCTS**: Adapt `agentq/core/mcts/browser_mcts.py` to work within `MCTSDecisionNode`, taking and returning `GraphState`.
*   **Memory**: Integrate `agentq/core/memory/ltm.py` into `MemoryNode` or as a utility function called by other nodes.
*   **Utils**: Ensure all utility functions (`agentq/utils/*.py`) are accessible and used correctly within the new node structure.

### 3.6 Testing and Evaluation

1.  **Unit Tests**: Write unit tests for each individual node to ensure its functionality is correct in isolation.
2.  **Integration Tests**: Create integration tests for the entire `langgraph` flow, simulating various scenarios and tasks.
3.  **End-to-End Tests**: Adapt existing end-to-end tests (if any) or create new ones to validate the complete agent's performance on real-world web tasks.
4.  **Debugging**: Utilize `langgraph`'s built-in visualization tools (if available) to debug the graph flow.

## 4. Gemini Model Integration Details

*   **Model Selection**: Prioritize `gemini-pro` for text-based reasoning (Planner, Actor, Critic) and `gemini-pro-vision` for multimodal tasks (VisionNode).
*   **API Calls**: Use `litellm` for consistent API calls across different Gemini models and for potential future model switching.
*   **Prompt Engineering**: Carefully design prompts for each LLM interaction within the nodes to ensure optimal performance and adherence to the agent's goals. This includes providing relevant context from the `GraphState` (e.g., current DOM, plan, action history).
*   **Rate Limiting/Error Handling**: Implement robust error handling and retry mechanisms for LLM API calls.

## 5. Future Enhancements

*   **Human-in-the-Loop**: Easily integrate human feedback points using `langgraph`'s capabilities.
*   **Tool Calling**: Leverage Gemini's function calling capabilities to directly invoke browser actions or other tools from the LLM's response.
*   **Self-Correction Loops**: Enhance `CriticNode` and `PlannerNode` to create more sophisticated self-correction and re-planning loops.
*   **Observability**: Implement logging and tracing for each node execution to better understand the agent's behavior.

This detailed plan provides a roadmap for migrating AgentQ to `langgraph` with Gemini models, ensuring all existing functionalities are preserved and enhanced within a more robust and modular architecture.