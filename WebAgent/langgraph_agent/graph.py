from langgraph.graph import StateGraph, START, END
import asyncio
from .graph_state import GraphState
from .nodes.initialize_agent_node import initialize_agent_node
from .nodes.planner_node import planner_node
from .nodes.mcts_decision_node import mcts_decision_node
from .nodes.actor_node import actor_node
from .nodes.critic_node import critic_node
from .nodes.browser_env_node import browser_env_node
from .nodes.vision_node import vision_node
from .nodes.captcha_solver_node import captcha_solver_node
from .nodes.memory_node import memory_node
from .nodes.user_input_node import user_input_node
from .nodes.end_node import end_node


def create_agent_graph():
    workflow = StateGraph(GraphState)

    # Add nodes
    workflow.add_node("user_input", user_input_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("initialize_agent", initialize_agent_node)
    workflow.add_node("actor", actor_node)
    workflow.add_node("browser_env", browser_env_node)
    workflow.add_node("critic", critic_node)
    workflow.add_node("mcts_decision", mcts_decision_node)
    workflow.add_node("vision", vision_node)
    workflow.add_node("captcha_solver", captcha_solver_node)
    workflow.add_node("memory", memory_node)
    workflow.add_node("end_task", end_node)

    
    # Define edges
    workflow.add_edge(START, "user_input")
    workflow.add_edge("user_input", "initialize_agent")
    workflow.add_edge("initialize_agent", "planner")
    workflow.add_edge("planner", "actor")
    workflow.add_edge("actor", "critic")
        

    # Conditional transitions from critic
    workflow.add_conditional_edges(
        "critic",
        lambda state: "browser_env" if not state.needs_replan and not state.is_task_complete else ("planner" if state.needs_replan else ("memory" if state.memory_required else "end_task")),
        {
            "browser_env": "browser_env",
            "planner": "planner",
            "end_task": "end_task",
            "memory": "memory",
        },
    )

    workflow.add_edge("browser_env", "vision")

    # Conditional transitions from vision
    workflow.add_conditional_edges(
        "vision",
        lambda state: "captcha_solver" if state.captcha_detected else ("critic" if state.is_task_complete else "mcts_decision"),
        {
            "captcha_solver": "captcha_solver",
            "critic": "critic",
            "mcts_decision": "mcts_decision",
        },
    )

    workflow.add_conditional_edges(
        "captcha_solver",
        lambda state: "browser_env" if not state.captcha_detected else "planner", # Assuming if captcha is solved, re-attempt original action, else re-plan
        {
            "browser_env": "browser_env",
            "planner": "planner",
        },
    )

    workflow.add_conditional_edges(
        "mcts_decision",
        lambda state: "critic" if not state.needs_replan else "planner", # Assuming if captcha is solved, re-attempt original action, else re-plan
        {
            "critic": "critic",
            "planner": "planner",
        },
    )

    # Example of how memory and user_input could be integrated (can be called from various nodes)
    # For simplicity, not adding direct edges for them in the main flow yet.
    # They would likely be sub-graphs or called as functions within other nodes.

    # Set finish point (can be multiple, or conditional)
    workflow.add_edge("end_task", END)


    return workflow.compile()

if __name__ == "__main__":
    async def run_graph():
        graph = create_agent_graph()
        # You can visualize the graph using graph.get_graph().draw_png("agent_graph.png")
        
        initial_state = {"task": "Perform a web search for 'LangGraph'"} # Pass initial state as a dictionary
        
        print("Starting graph stream...")
        async for s in graph.stream(initial_state):
            print(s)
        print("Graph stream finished.")

    asyncio.run(run_graph())
