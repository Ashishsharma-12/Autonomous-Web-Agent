import pytest
from unittest.mock import AsyncMock, patch
from WebAgent.langgraph_agent.graph import create_agent_graph
from WebAgent.langgraph_agent.graph_state import GraphState

@pytest.mark.asyncio
async def test_graph_compiles_and_streams():
    # Mock all external async calls to prevent actual API calls and browser interactions
    with patch('WebAgent.core.web_driver.playwright_utils.initialize_browser', new_callable=AsyncMock, return_value="mock_browser"),\
         patch('WebAgent.core.web_driver.playwright_utils.navigate', new_callable=AsyncMock),\
         patch('WebAgent.core.web_driver.playwright_utils.get_current_url', new_callable=AsyncMock, return_value="http://mock.com"),\
         patch('WebAgent.core.web_driver.playwright_utils.get_dom_content', new_callable=AsyncMock, return_value="mock_dom"),\
         patch('WebAgent.core.web_driver.playwright_utils.get_accessibility_tree', new_callable=AsyncMock, return_value="mock_tree"),\
         patch('WebAgent.core.web_driver.playwright_utils.take_screenshot', new_callable=AsyncMock, return_value="mock_screenshot.png"),\
         patch('WebAgent.core.web_driver.playwright_utils.close_browser', new_callable=AsyncMock),\
         patch('WebAgent.core.skills.skills.click_element', new_callable=AsyncMock),\
         patch('WebAgent.core.skills.skills.type_text', new_callable=AsyncMock),\
         patch('WebAgent.core.skills.skills.scroll_page', new_callable=AsyncMock),\
         patch('WebAgent.core.skills.skills.extract_content', new_callable=AsyncMock, return_value="mock_extracted"),\
         patch('WebAgent.core.skills.skills.wait', new_callable=AsyncMock),\
         patch('WebAgent.utils.llm_client.gemini_llm_client.generate_response', new_callable=AsyncMock, return_value="1. Mock Plan Step"),\
         patch('WebAgent.utils.llm_client.gemini_llm_client.generate_multimodal_response', new_callable=AsyncMock, return_value="SUMMARY: Mock Vision. CAPTCHA_DETECTED: False"),\
         patch('WebAgent.core.agent.captcha_agent.captcha_agent.solve_captcha', new_callable=AsyncMock, return_value=None),\
         patch('WebAgent.core.memory.ltm.ltm.store_memory', new_callable=AsyncMock),\
         patch('WebAgent.core.memory.ltm.ltm.retrieve_memory', new_callable=AsyncMock, return_value=[]):

        graph = create_agent_graph()
        
        initial_state_dict = {"task": "Perform a mock task"}
        
        # Stream through the graph and collect states
        states = []
        async for s in graph.astream(initial_state_dict):
            states.append(s)
        
        # Assert that some states were produced (indicating the graph ran)
        assert len(states) > 0
        
        # Optionally, check the final state
        final_state = states[-1]
        assert isinstance(final_state, dict) # LangGraph stream yields dicts
        assert "end_task" in final_state # Ensure the end node was reached
        assert final_state["end_task"]["is_task_complete"] # Check the final state of the task
