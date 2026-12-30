from playwright.sync_api import Page, expect


def test_acorns_monthly(page: Page):
    page.goto("https://app.impact.com", wait_until="domcontentloaded")

    # Confirm you're logged in (not bounced to the login page)
    expect(page.locator(":text-is('Reports')")).to_be_visible(timeout=60000)

    page.locator(":text-is('Reports')").click()
    # ... rest of your steps ...