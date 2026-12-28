"""Browser E2E against live Vite, FastAPI and PostgreSQL services."""
import os
import time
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
        org_submit = page.locator("section.workspacePanel form.inlineForm button")
        org_submit.click()
        expect(org_submit).to_be_enabled(timeout=15000)
        page.get_by_label("عنوان پروژه").fill("E2E Research Project")
        page.get_by_label("هدف پژوهش").fill("Verify browser to database persistence")
        project_submit = page.locator("section.workspacePanel form.workspaceForm button").first
        project_submit.click()
        expect(project_submit).to_be_enabled(timeout=15000)
        page.reload(wait_until="networkidle")
        org_select = page.locator(".workspaceSectionHead select")
        expect(org_select.locator("option", has_text="E2E Research Org")).to_have_count(1, timeout=15000)
        org_select.select_option(label="E2E Research Org")
        expect(org_select).to_have_value(org_select.locator("option", has_text="E2E Research Org").get_attribute("value"))
        page.screenshot(path="/tmp/pinosys-after-project.png", full_page=True)
        project_state = page.evaluate("""async () => {
          const orgId = document.querySelector(".workspaceSectionHead select").value;
          const response = await fetch("/api/v1/research/projects", {credentials:"include", headers:{"X-Organization-Id":orgId}});
          return {orgId, status:response.status, projects:await response.json(),
                  pageText:document.body.innerText};
        }""")
        assert any(p["title"] == "E2E Research Project" for p in project_state["projects"]), project_state
        expect(page.get_by_text("E2E Research Project")).to_be_visible(timeout=15000)
        record_panel = page.locator("section.workspacePanel").filter(
            has=page.get_by_role("heading", name="سوابق پژوهش")
        )
        record_form = record_panel.locator("form.workspaceForm")
        record_form.locator("input").fill("E2E Finding")
        record_form.locator("textarea").fill("Browser submitted content")
        record_submit = record_form.locator("button")
        expect(record_submit).to_be_enabled(timeout=15000)
        record_submit.click()
        expect(page.get_by_text("E2E Finding").first).to_be_visible()
        expect(page.get_by_text("E2E Research Project")).to_be_visible()

        # Exercise the typed research domain through the real workspace UI.
        artifacts_panel = page.locator(".researchArtifactsPanel")
        expect(artifacts_panel.get_by_role("heading", name="مدل ساختاریافته پژوهش")).to_be_visible()
        artifacts_panel.get_by_label("نوع موجودیت").select_option("question")
        artifacts_panel.get_by_label("عنوان").fill("E2E Research Question")
        artifacts_panel.get_by_label("شرح / محتوای پژوهشی").fill("Does intervention X improve outcome Y?")
        artifacts_panel.get_by_role("button", name="ثبت موجودیت").click()
        expect(artifacts_panel.get_by_text("E2E Research Question")).to_be_visible()

        artifacts_panel.get_by_label("نوع موجودیت").select_option("evidence")
        artifacts_panel.get_by_label("عنوان").fill("E2E Evidence")
        artifacts_panel.get_by_label("شرح / محتوای پژوهشی").fill("Measured outcome from the test dataset")
        artifacts_panel.get_by_label("نشانی منبع شواهد").fill("https://example.test/e2e-evidence")
        artifacts_panel.get_by_role("button", name="ثبت موجودیت").click()
        expect(artifacts_panel.get_by_text("E2E Evidence").first).to_be_visible()

        artifacts_panel.get_by_label("نوع موجودیت").select_option("finding")
        artifacts_panel.get_by_label("عنوان").fill("E2E Finding Artifact")
        artifacts_panel.get_by_label("شرح / محتوای پژوهشی").fill("The evidence supports an improvement")
        artifacts_panel.get_by_role("button", name="ثبت موجودیت").click()
        expect(artifacts_panel.get_by_text("E2E Finding Artifact").first).to_be_visible()

        artifacts_panel.get_by_label("از موجودیت").select_option(label="شواهد · E2E Evidence")
        artifacts_panel.get_by_label("به موجودیت").select_option(label="یافته · E2E Finding Artifact")
        artifacts_panel.get_by_label("نوع رابطه").select_option("supports")
        artifacts_panel.get_by_role("button", name="ایجاد رابطه").click()
        expect(artifacts_panel.get_by_text("E2E Finding Artifact").last).to_be_visible()

        evidence_card = artifacts_panel.locator(".workspaceListItem").filter(has_text="E2E Evidence")
        evidence_card.get_by_role("button", name="نسخه جدید").click()
        artifacts_panel.get_by_label("محتوای نسخه جدید").fill("Revised evidence description")
        artifacts_panel.get_by_role("button", name="ثبت نسخه جدید").click()
        expect(evidence_card.get_by_text("نسخه: 2")).to_be_visible()
        # Wait for the independent PostgreSQL-backed consumer to publish the projection.
        projection_state = {"events": [], "projections": []}
        for _ in range(30):
            page.reload(wait_until="networkidle")
            org_select = page.locator(".workspaceSectionHead select")
            expect(org_select.locator("option", has_text="E2E Research Org")).to_have_count(1, timeout=15000)
            org_select.select_option(label="E2E Research Org")
            projection_state = page.evaluate("""async () => {
              const orgId = document.querySelector(".workspaceSectionHead select").value;
              const headers = {"X-Organization-Id":orgId};
              const [eventsResponse, projectionResponse] = await Promise.all([
                fetch("/api/v1/integration/events", {credentials:"include",headers}),
                fetch("/api/v1/rdm/research-projections", {credentials:"include",headers})
              ]);
              return {orgId, events:await eventsResponse.json(), projections:await projectionResponse.json()};
            }""")
            if projection_state["projections"]:
                break
            time.sleep(1)
        assert projection_state["projections"], projection_state
        assert any(e["status"] == "processed" for e in projection_state["events"]), projection_state
        record_state = page.evaluate("""async () => {
          const orgId = document.querySelector(".workspaceSectionHead select").value;
          const projectResponse = await fetch("/api/v1/research/projects", {credentials:"include",headers:{"X-Organization-Id":orgId}});
          const projects = await projectResponse.json();
          const response = await fetch("/api/v1/research/records?project_id=" + encodeURIComponent(projects[0].id), {credentials:"include",headers:{"X-Organization-Id":orgId}});
          return {projects, records:await response.json(), pageText:document.body.innerText};
        }""")
        assert any(r["title"] == "E2E Finding" for r in record_state["records"]), record_state
        page.screenshot(path="/tmp/pinosys-after-projection.png", full_page=True)
        expect(page.get_by_text("research-workspace")).to_be_visible(timeout=15000)
        expect(page.get_by_text("E2E Finding").first).to_be_visible(timeout=15000)
        expect(page.get_by_text("E2E Research Project")).to_be_visible()

        # Verify the same browser session can switch locale without losing the session.
        page.screenshot(path="/tmp/pinosys-workspace-e2e.png", full_page=True)
        record_panel.locator(".workspaceListItem button.textButton").first.click()
        record_panel.locator(".workspaceListItem form textarea").fill("Updated from real browser UI")
        record_panel.get_by_role("button", name="ذخیره تغییرات").click()
        expect(page.get_by_text("Updated from real browser UI")).to_be_visible()
        page.reload(wait_until="networkidle")
        org_select = page.locator(".workspaceSectionHead select")
        expect(org_select.locator("option", has_text="E2E Research Org")).to_have_count(1, timeout=15000)
        org_select.select_option(label="E2E Research Org")
        expect(page.get_by_text("Updated from real browser UI")).to_be_visible()
        page.get_by_role("button", name="EN").click()
        expect(page.get_by_role("heading", name="PinoSys Workspace")).to_be_visible()
        expect(page.get_by_text("E2E Finding").first).to_be_visible()
        page.get_by_role("button", name="Sign out").click()
        expect(page.get_by_role("heading", name="PinoSys Workspace")).to_be_visible()
        protected = page.evaluate("fetch('/api/v1/auth/me', {credentials:'include'}).then(r => r.status)")
        assert protected == 401
        browser.close()
