"""Browser E2E against live Vite, FastAPI and PostgreSQL services."""
import os
from playwright.sync_api import sync_playwright, expect

BASE_URL = os.getenv("E2E_BASE_URL", "http://127.0.0.1:5173")

def test_workspace_browser_flow():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(BASE_URL, wait_until="networkidle")
        page.locator('a[href="#workspace"]').click()
        expect(page.get_by_role("heading", name="فضای کار PinoSys")).to_be_visible()

        page.get_by_role("button", name="راه‌اندازی مالک اولیه").click()
        page.get_by_label("نام نمایشی").fill("E2E Owner")
        page.get_by_label("کلید راه‌اندازی اولیه").fill(os.environ["BOOTSTRAP_TOKEN"])
        page.get_by_label("ایمیل").fill("e2e-owner@example.test")
        page.get_by_label("گذرواژه (حداقل ۱۲ نویسه)").fill("correct horse battery staple")
        page.get_by_role("button", name="ادامه").click()
        expect(page.get_by_role("heading", name="سازمان")).to_be_visible()

        page.get_by_placeholder("نام سازمان جدید").fill("E2E Research Org")
        page.get_by_role("button", name="ایجاد سازمان").click()
        page.get_by_label("عنوان پروژه").fill("E2E Research Project")
        page.get_by_label("هدف پژوهش").fill("Verify browser to database persistence")
        page.get_by_role("button", name="ایجاد پروژه").click()
        page.get_by_label("عنوان رکورد").fill("E2E Finding")
        page.get_by_label("یادداشت یا یافته").fill("Browser submitted content")
        page.get_by_role("button", name="ثبت رکورد").click()
        expect(page.get_by_text("E2E Finding")).to_be_visible()
        expect(page.get_by_text("E2E Research Project")).to_be_visible()
        expect(page.get_by_text("research-workspace")).to_be_visible()

        page.reload(wait_until="networkidle")
        page.locator(".workspaceSectionHead select").select_option(label="E2E Research Org")
        expect(page.get_by_text("E2E Finding")).to_be_visible()
        expect(page.get_by_text("E2E Research Project")).to_be_visible()

        # Verify the same browser session can switch locale without losing the session.
        page.screenshot(path="/tmp/pinosys-workspace-e2e.png", full_page=True)
        updated = page.evaluate("""async () => {
          const login = await fetch('/api/v1/auth/login', {
            method: 'POST', credentials: 'include', headers: {'Content-Type':'application/json'},
            body: JSON.stringify({email:'e2e-owner@example.test', password:'correct horse battery staple'})
          });
          const session = await login.json();
          const projects = await fetch('/api/v1/research/projects', {credentials:'include',headers:{'X-Organization-Id':document.querySelector('.workspaceSectionHead select').value}});
          const projectRows = await projects.json();
          const records = await fetch('/api/v1/research/records?project_id=' + encodeURIComponent(projectRows[0].id), {credentials:'include',headers:{'X-Organization-Id':document.querySelector('.workspaceSectionHead select').value}});
          const recordRows = await records.json();
          const response = await fetch('/api/v1/research/records/' + recordRows[0].id, {
            method: 'PATCH', credentials: 'include',
            headers: {'Content-Type':'application/json','X-CSRF-Token':session.csrf_token,'X-Organization-Id':document.querySelector('.workspaceSectionHead select').value},
            body: JSON.stringify({content:'Updated from real browser'})
          });
          return {status: response.status, body: await response.json()};
        }""")
        assert updated["status"] == 200
        page.reload(wait_until="networkidle")
        page.locator(".workspaceSectionHead select").select_option(label="E2E Research Org")
        expect(page.get_by_text("Updated from real browser")).to_be_visible()
        page.get_by_role("button", name="EN").click()
        expect(page.get_by_role("heading", name="PinoSys Workspace")).to_be_visible()
        expect(page.get_by_text("E2E Finding")).to_be_visible()
        page.get_by_role("button", name="Sign out").click()
        expect(page.get_by_role("heading", name="PinoSys Workspace")).to_be_visible()
        protected = page.evaluate("fetch('/api/v1/auth/me', {credentials:'include'}).then(r => r.status)")
        assert protected == 401
        browser.close()
