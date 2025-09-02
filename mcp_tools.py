import os
import base64
from typing import Optional, Dict, Any
from browser_manager import get_browser_manager


DEFAULT_NAV_TIMEOUT_MS = int(os.getenv("BROWSER_NAV_TIMEOUT_MS", "30000"))


async def take_screenshot(
    url: str,
    selector: Optional[str] = None,
    full_page: bool = False,
) -> Dict[str, Any]:
    """Navigate to a URL and return a base64 screenshot.

    Args:
        url: Target URL to open.
        selector: If provided, screenshot only this element.
        full_page: If True, capture full page.

    Returns:
        Dict with keys: image_base64, width, height, full_page, url
    """
    browser_manager = await get_browser_manager()
    context = await browser_manager.get_context()
    page = await context.new_page()
    try:
        response = await page.goto(url, timeout=DEFAULT_NAV_TIMEOUT_MS, wait_until="load")
        if response is None or not response.ok:
            status = None if response is None else response.status
            raise RuntimeError(f"Navigation failed: {status}")

        clip_kwargs = {}
        if selector:
            element = await page.wait_for_selector(selector, timeout=DEFAULT_NAV_TIMEOUT_MS)
            if element is None:
                raise RuntimeError(f"Selector not found: {selector}")
            box = await element.bounding_box()
            if not box:
                raise RuntimeError("Could not determine element bounding box")
            clip_kwargs["clip"] = {
                "x": box["x"],
                "y": box["y"],
                "width": box["width"],
                "height": box["height"],
            }

        image_bytes = await page.screenshot(full_page=full_page, **clip_kwargs)
        image_b64 = base64.b64encode(image_bytes).decode("ascii")
        size = await page.evaluate("({ w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight })")
        return {
            "image_base64": image_b64,
            "width": size.get("w"),
            "height": size.get("h"),
            "full_page": full_page,
            "url": url,
        }
    finally:
        await page.close()


async def read_text(
    url: str,
    selector: Optional[str] = None,
) -> Dict[str, Any]:
    """Navigate to a URL and return visible text content.

    Args:
        url: Target URL to open.
        selector: If provided, extract inner_text of this element; else body.

    Returns:
        Dict with keys: text, url, selector
    """
    browser_manager = await get_browser_manager()
    context = await browser_manager.get_context()
    page = await context.new_page()
    try:
        await page.goto(url, timeout=DEFAULT_NAV_TIMEOUT_MS)
        if selector:
            await page.wait_for_selector(selector, timeout=DEFAULT_NAV_TIMEOUT_MS)
            text = await page.inner_text(selector)
        else:
            text = await page.inner_text("body")
        return {
            "text": text,
            "url": url,
            "selector": selector,
        }
    finally:
        await page.close()


async def navigate_to(url: str) -> Dict[str, Any]:
    browser_manager = await get_browser_manager()
    context = await browser_manager.get_context()
    page = await context.new_page()
    try:
        response = await page.goto(url, timeout=DEFAULT_NAV_TIMEOUT_MS, wait_until="load")
        if response is None or not response.ok:
            status = None if response is None else response.status
            raise RuntimeError(f"Navigation failed: {status}")
        title = await page.title()
        return {"url": page.url, "title": title}
    finally:
        await page.close()


async def click_element(url: str, selector: str, return_screenshot: bool = False) -> Dict[str, Any]:
    browser_manager = await get_browser_manager()
    context = await browser_manager.get_context()
    page = await context.new_page()
    try:
        response = await page.goto(url, timeout=DEFAULT_NAV_TIMEOUT_MS, wait_until="load")
        if response is None or not response.ok:
            status = None if response is None else response.status
            raise RuntimeError(f"Navigation failed: {status}")
        element = await page.wait_for_selector(selector, timeout=DEFAULT_NAV_TIMEOUT_MS)
        if element is None:
            raise RuntimeError(f"Selector not found: {selector}")
        await element.click()
        result: Dict[str, Any] = {"clicked": True, "url": page.url}
        if return_screenshot:
            image_bytes = await page.screenshot(full_page=False)
            result["image_base64"] = base64.b64encode(image_bytes).decode("ascii")
        return result
    finally:
        await page.close()


async def fill_field(url: str, selector: str, text: str, return_screenshot: bool = False) -> Dict[str, Any]:
    browser_manager = await get_browser_manager()
    context = await browser_manager.get_context()
    page = await context.new_page()
    try:
        response = await page.goto(url, timeout=DEFAULT_NAV_TIMEOUT_MS, wait_until="load")
        if response is None or not response.ok:
            status = None if response is None else response.status
            raise RuntimeError(f"Navigation failed: {status}")
        element = await page.wait_for_selector(selector, timeout=DEFAULT_NAV_TIMEOUT_MS)
        if element is None:
            raise RuntimeError(f"Selector not found: {selector}")
        await element.fill(text)
        result: Dict[str, Any] = {"filled": True, "url": page.url}
        if return_screenshot:
            image_bytes = await page.screenshot(full_page=False)
            result["image_base64"] = base64.b64encode(image_bytes).decode("ascii")
        return result
    finally:
        await page.close()


