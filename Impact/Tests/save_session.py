import os
from playwright.sync_api import sync_playwright

AUTH_FILE = "auth/impact_auth.json"


os.makedirs("auth", exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    page.goto("https://app.impact.com", wait_until="commit")

    page.get_by_role("textbox").first.fill("sjayabal@forbesadvisor.com")
    page.get_by_text("Continue", exact=True).click()
    page.get_by_placeholder("Password").fill("Sinzy123&")
    page.get_by_text("Sign In", exact=True).click()

    # Enter the authenticator code manually in the browser window,
    # then wait until you are on the logged-in page
    page.wait_for_url("**/secure/**", timeout=180000)   # TODO: adjust to your post-login URL
    # or simply: input("Finish login in the browser, then press Enter here...")

    context.storage_state(path=AUTH_FILE)
    print(f"Session saved to {AUTH_FILE}")
    browser.close()