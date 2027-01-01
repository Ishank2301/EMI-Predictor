from playwright.sync_api import sync_playwright, expect

with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 375, "height": 800})
    page.goto("http://api:8000")
    for field, value in {'amount': 120000, 'months': 12, 'rate': 0, 'budget': 0}.items():
        page.locator("#" + field).fill(str(value))
    page.locator("form button").click()
    expect(page.locator("#results")).to_contain_text("₹10,000.00")
    browser.close()
