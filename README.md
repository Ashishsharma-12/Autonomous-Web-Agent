# AgentQ Refactoring with LangGraph and Gemini Models

This project is a refactoring of the existing AgentQ web automation agent to leverage the `langgraph` framework for orchestrating its decision-making and execution flow, and to utilize Gemini models for all Large Language Model (LLM) interactions.

## Project Structure

```
agentq/
├── core/
│   ├── agent/
│   │   └── captcha_agent.py
│   ├── memory/
│   │   └── ltm.py
│   ├── skills/
│   │   └── skills.py
│   └── web_driver/
│       └── playwright_utils.py
├── langgraph_agent/
│   ├── nodes/
│   │   ├── actor_node.py
│   │   ├── browser_env_node.py
│   │   ├── captcha_solver_node.py
│   │   ├── critic_node.py
│   │   ├── end_node.py
│   │   ├── initialize_agent_node.py
│   │   ├── mcts_decision_node.py
│   │   ├── memory_node.py
│   │   ├── planner_node.py
│   │   └── user_input_node.py
│   ├── graph_state.py
│   └── graph.py
└── utils/
    └── llm_client.py
requirements.txt
README.md
```

## Setup and Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd <your-repo-name>
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: .\venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Install Playwright browser binaries:**
    ```bash
    playwright install
    ```

5.  **Configure Gemini API Key:**
    Obtain a Gemini API key from [Google AI Studio](https://aistudio.google.com/)
    Set it as an environment variable named `GEMINI_API_KEY`:

    *   **On Linux/macOS:**
        ```bash
        export GEMINI_API_KEY="YOUR_API_KEY_HERE"
        ```
    *   **On Windows (Command Prompt):**
        ```bash
        set GEMINI_API_KEY="YOUR_API_KEY_HERE"
        ```
    *   **On Windows (PowerShell):**
        ```powershell
        $env:GEMINI_API_KEY="YOUR_API_KEY_HERE"
        ```
    Replace `YOUR_API_KEY_HERE` with your actual API key.

## Running the Agent (Conceptual)

To run the conceptual AgentQ graph, execute the `graph.py` file:

```bash
python agentq/langgraph_agent/graph.py
```

This will demonstrate the asynchronous flow of the agent through its various nodes, printing messages to the console. Note that actual browser interactions and complex LLM responses will be simulated as the `captcha_agent`, `ltm`, and `mcts_decision_node` modules contain conceptual logic.

## Further Development

To make this project fully functional, you will need to replace the conceptual logic with actual implementations for:

*   **`agentq/core/agent/captcha_agent.py`**: Implement real captcha solving logic (e.g., integration with a third-party service or a custom ML model).
*   **`agentq/core/memory/ltm.py`**: Implement a robust Long Term Memory system (e.g., using a database, vector embeddings, and advanced retrieval techniques).
*   **`agentq/langgraph_agent/nodes/mcts_decision_node.py`**: Implement the full Monte Carlo Tree Search algorithm for decision-making.

## Testing

*   **Unit Tests:** Write unit tests for each individual function and node.
*   **Integration Tests:** Test the entire LangGraph flow with specific tasks.
*   **End-to-End Tests:** Validate the agent's performance on real-world web tasks.
