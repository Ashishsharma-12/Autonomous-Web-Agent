import asyncio
from WebAgent.core.web_driver.playwright_utils import _page


async def click_element(selector: str):
    """
    Clicks an element using Playwright asynchronously.

    Args:
        selector (str): The CSS selector of the element to click.

    Raises:
    """
    print(f"Skills: Clicking element with selector {selector}...")
    try:
        if _page: await _page.click(selector)
    except Exception as e:
        print(f"Skills: Error clicking element {selector}: {e}")
        raise

async def type_text(selector: str, value: str):
    """
    Types text into an element using Playwright asynchronously.

    Args:
        selector (str): The CSS selector of the element to type into.
        value (str): The text to type into the element.

    Raises:
    """
    print(f"Skills: Typing \"{value}\" into {selector}...")
    try:
        if _page: await _page.fill(selector, value)
    except Exception as e:
        print(f"Skills: Error typing into {selector}: {e}")
        raise

async def scroll_page(direction: str):
    """
    Scrolls the page asynchronously.

    Args:
        direction (str): The direction to scroll. Can be "up" or "down".

    Raises:
    """
    print(f"Skills: Scrolling {direction}...")
    try:
        if _page:
            if direction == "down":
                await _page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            elif direction == "up":
                await _page.evaluate("window.scrollTo(0, 0)")
    except Exception as e:
        print(f"Skills: Error scrolling {direction}: {e}")
        raise

async def extract_content(selector: str) -> str:
    """
    Extracts content from an element asynchronously.

    Args:
        selector (str): The CSS selector of the element to extract content from.

    Returns:
        str: The extracted content from the element.

    Raises:
    """
    print(f"Skills: Extracting content from {selector}...")
    try:
        if _page:
            element = await _page.query_selector(selector)
            if element: return await element.inner_text()
        return ""
    except Exception as e:
        print(f"Skills: Error extracting content from {selector}: {e}")
        raise

async def wait(seconds: float):
    """
    Waits for a specified number of seconds asynchronously.

    Args:
        seconds (float): The number of seconds to wait.

    Raises:
    """
    print(f"Skills: Waiting for {seconds} seconds...")
    await asyncio.sleep(seconds)
