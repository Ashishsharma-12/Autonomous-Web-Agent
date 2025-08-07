import pytest
from unittest.mock import AsyncMock, patch
from WebAgent.langgraph_agent.graph_state import GraphState
from WebAgent.langgraph_agent.nodes.initialize_agent_node import initialize_agent_node
from WebAgent.langgraph_agent.nodes.planner_node import planner_node
from WebAgent.langgraph_agent.nodes.actor_node import actor_node
from WebAgent.langgraph_agent.nodes.critic_node import critic_node
from WebAgent.langgraph_agent.nodes.browser_env_node import browser_env_node
from WebAgent.langgraph_agent.nodes.vision_node import vision_node

@pytest.fixture
def initial_state():
    return GraphState(task="Test Task")

@pytest.mark.asyncio
async def test_initialize_agent_node(initial_state):
    with patch('WebAgent.core.web_driver.playwright_utils.initialize_browser', new_callable=AsyncMock) as mock_init_browser:
        mock_init_browser.return_value = "mock_browser_instance"
        
        state = await initialize_agent_node(initial_state)
        
        assert state.thought_process == "Agent initialized. Ready to plan."
        assert not state.is_task_complete
        mock_init_browser.assert_called_once()

@pytest.mark.asyncio
async def test_planner_node(initial_state):
    with patch('WebAgent.utils.llm_client.gemini_llm_client.generate_response', new_callable=AsyncMock) as mock_generate_content:
        mock_generate_content.return_value = "1. Step One\n2. Step Two"
        
        state = await planner_node(initial_state)
        
        assert state.plan == ["1. Step One", "2. Step Two"]
        assert "Planner LLM generated a plan" in state.thought_process
        mock_generate_content.assert_called_once()

@pytest.mark.asyncio
async def test_actor_node(initial_state):
    with patch('WebAgent.utils.llm_client.gemini_llm_client.generate_response', new_callable=AsyncMock) as mock_generate_content:
        mock_generate_content.return_value = "CLICK:#someButton"
        
        state = await actor_node(initial_state)
        
        assert state.action == {"type": "CLICK", "params": "#someButton"}
        assert "Actor LLM proposed action" in state.thought_process
        mock_generate_content.assert_called_once()

@pytest.mark.asyncio
async def test_critic_node_proceed(initial_state):
    with patch('WebAgent.utils.llm_client.gemini_llm_client.generate_response', new_callable=AsyncMock) as mock_generate_content:
        mock_generate_content.return_value = "PROCEED"
        initial_state.action = {"type": "NAVIGATE", "params": "http://www.google.com"}
        
        state = await critic_node(initial_state)
        
        assert not state.needs_replan
        assert not state.is_task_complete
        assert "Critic approved action" in state.thought_process
        mock_generate_content.assert_called_once()

@pytest.mark.asyncio
async def test_browser_env_node_navigate(
    initial_state
):
    with patch('WebAgent.core.web_driver.playwright_utils.navigate', new_callable=AsyncMock) as mock_navigate:
        with patch('WebAgent.core.web_driver.playwright_utils.get_current_url', new_callable=AsyncMock, return_value="http://new.com"):
            with patch('WebAgent.core.web_driver.playwright_utils.get_dom_content', new_callable=AsyncMock, return_value="mock_dom"):
                with patch('WebAgent.core.web_driver.playwright_utils.get_accessibility_tree', new_callable=AsyncMock, return_value="mock_tree"):
                    with patch('WebAgent.core.web_driver.playwright_utils.take_screenshot', new_callable=AsyncMock, return_value="mock_screenshot.png"):
                        initial_state.action = {"type": "NAVIGATE", "params": "http://www.google.com"}
                        state = await browser_env_node(initial_state)
                        
                        mock_navigate.assert_called_once_with("http://www.google.com")
                        assert state.current_url == "http://new.com"
                        assert "Navigated to" in state.observation
                        assert len(state.action_history) == 1
                        assert state.action_history[0]["outcome"] == "success"

@pytest.mark.asyncio
async def test_vision_node(initial_state):
    with patch('WebAgent.utils.llm_client.gemini_llm_client.generate_multimodal_response', new_callable=AsyncMock) as mock_generate_multimodal_content:
        mock_generate_multimodal_content.return_value = "SUMMARY: Page content. CAPTCHA_DETECTED: False"
        initial_state.screenshot_path = "test.png"
        
        state = await vision_node(initial_state)
        
        assert "Vision Summary: Page content." in state.observation
        assert not state.captcha_detected
        mock_generate_multimodal_content.assert_called_once()
