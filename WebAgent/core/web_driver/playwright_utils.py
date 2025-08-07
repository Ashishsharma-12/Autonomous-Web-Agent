from playwright.async_api import async_playwright

_browser = None
_page = None

async def initialize_browser():
    """
    Initializes and returns a Playwright browser instance asynchronously.
    """
    global _browser, _page
    print("PlaywrightUtils: Initializing browser...")
    try:
        p = await async_playwright().start()
        _browser = await p.chromium.launch(headless=False)
        _page = await _browser.new_page()
        print("PlaywrightUtils: Browser initialized.")
        return _browser
    except Exception as e:
        print(f"PlaywrightUtils: Error initializing browser: {e}")
        raise

async def navigate(url: str):
    """
    Navigates the browser to a given URL asynchronously.

    Args:
        url (str): The URL to navigate to.
        
    """
    global _page
    print(f"PlaywrightUtils: Navigating to {url}...")
    try:
        if _page: await _page.goto(url)
        print("PlaywrightUtils: Navigation successful.")
    except Exception as e:
        print(f"PlaywrightUtils: Error navigating to {url}: {e}")
        raise

async def get_dom_content() -> str:
    """
    Gets the full HTML content of the current page asynchronously.

    Returns:
        str: The full HTML content of the current page.

    """
    global _page
    print("PlaywrightUtils: Getting DOM content...")
    try:
        if _page: return await _page.content()
        return ""
    except Exception as e:
        print(f"PlaywrightUtils: Error getting DOM content: {e}")
        raise

async def get_accessibility_tree() -> str:
    """
    Gets the accessibility tree of the current page asynchronously.

    Returns:
        str: The accessibility tree of the current page.

    """
    global _page
    print("PlaywrightUtils: Getting accessibility tree...")
    try:
        if _page: return await _page.accessibility.snapshot()
        return ""
    except Exception as e:
        print(f"PlaywrightUtils: Error getting accessibility tree: {e}")
        raise

async def take_screenshot(path: str = "WebAgent/screnshots/screenshot.png") -> str:
    """
    Takes a screenshot of the current page asynchronously.

    Args:
        path (str, optional): The path to save the screenshot. Defaults to "screenshot.png".

    Returns:
        str: The path to the saved screenshot.

    """
    global _page
    print(f"PlaywrightUtils: Taking screenshot to {path}...")
    try:
        if _page: await _page.screenshot(path=path)
        return path
    except Exception as e:
        print(f"PlaywrightUtils: Error taking screenshot: {e}")
        raise

async def close_browser(browser_instance=None):
    """
    Closes the browser instance asynchronously.

    Args:
        browser_instance (Browser, optional): The browser instance to close. Defaults to None.

    """
    global _browser, _page
    print("PlaywrightUtils: Closing browser...")
    try:
        if _browser: await _browser.close()
        _browser = None
        _page = None
        print("PlaywrightUtils: Browser closed.")
    except Exception as e:
        print(f"PlaywrightUtils: Error closing browser: {e}")
        raise

async def get_current_url() -> str:
    """
    Gets the current URL of the page asynchronously.

    Returns:
        str: The current URL of the page.

    """
    global _page
    print("PlaywrightUtils: Getting current URL...")
    try:
        if _page: return _page.url
        return ""
    except Exception as e:
        print(f"PlaywrightUtils: Error getting current URL: {e}")
        raise
