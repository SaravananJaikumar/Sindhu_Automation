
import os
import re
from datetime import date, timedelta

from openpyxl import Workbook
from playwright.sync_api import Page, expect

# Format the date picker expects, e.g. "%m/%d/%Y" or "%Y-%m-%d"
DATE_FORMAT = "%m/%d/%Y"


def month_to_date():
    today = date.today()
    day = today.replace(day=1)
    while day <= today:
        yield day
        day += timedelta(days=1)


def set_date(page: Page, ui, day: date):
    date_field = ui.locator('div.ci-date-picker-input[placeholder="any time"]')

    # Open the filter panel only if it is closed
    if not date_field.is_visible():
        ui.locator(".h-icon.mr-1[data-icon='filter']").click()
        expect(date_field).to_be_visible(timeout=30000)

    date_field.click()
    page.keyboard.press("ControlOrMeta+A")
    page.keyboard.type(day.strftime(DATE_FORMAT), delay=50)

    # Click the date field again; Submit gets enabled only after this
    date_field.click()
    page.wait_for_timeout(500)

    ui.locator("//div[normalize-space()='Submit']").click()


def read_revenue(page: Page) -> str:
    dash = page.locator("#dash").content_frame
    revenue = (
        dash.locator("div")
        .filter(has_text=re.compile(r"^\$[\d,]+\.\d{2}$"))
        .nth(2)
    )

    # Give the dashboard time to start refreshing, so the old value isn't read
    page.wait_for_timeout(3000)
    expect(revenue).to_be_visible(timeout=30000)

    # Accept the value once it is unchanged for 3 checks in a row
    previous, stable = None, 0
    for _ in range(30):
        current = revenue.inner_text().strip()
        stable = stable + 1 if current == previous else 0
        if stable == 3:
            return current
        previous = current
        page.wait_for_timeout(1000)
    raise AssertionError("Revenue value did not settle")


def test_datalign(page: Page):
    page.goto("https://portal.datalignadvisory.com")
    page.locator("#username").fill("cthermistocleous@forbes.com")
    page.locator("//button[normalize-space()='Continue']").click()
    page.locator("//label[@id='password-label']").fill("Engl@nd1977")
    page.locator("//button[normalize-space()='Continue']").click()

    # If the filter icon and date field are NOT inside the #dash iframe,
    # change this to: ui = page
    ui = page.locator("#dash").content_frame
    expect(ui.locator(".h-icon.mr-1[data-icon='filter']")).to_be_visible(timeout=60000)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Daily Revenue"
    sheet.append(["Date", "Revenue"])
    sheet.column_dimensions["A"].width = 14
    sheet.column_dimensions["B"].width = 16
    filename = f"datalign_revenue_{date.today():%Y_%m}.xlsx"

    for day in month_to_date():
        set_date(page, ui, day)
        text = read_revenue(page)

        sheet.append([day, float(text.replace("$", "").replace(",", ""))])
        sheet.cell(sheet.max_row, 1).number_format = "yyyy-mm-dd"
        sheet.cell(sheet.max_row, 2).number_format = "$#,##0.00"
        workbook.save(filename)  # save each row so a failure loses nothing
        print(f"{day}: {text}")