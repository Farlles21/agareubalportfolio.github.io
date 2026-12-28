"""OrangeHRM demo practice tests, TC-01 to TC-13.
The demo is shared by many people, so data can change while the tests run."""
import re
import uuid
from playwright.sync_api import Page, expect

BASE = "https://opensource-demo.orangehrmlive.com/web/index.php"
expect.set_options(timeout=30000)


def submit_login(page: Page, username="Admin", password="admin123"):
    page.goto(f"{BASE}/auth/login")
    page.fill("input[name='username']", username)
    page.fill("input[name='password']", password)
    page.click("button[type='submit']")


def login(page: Page):
    submit_login(page)
    expect(page).to_have_url(re.compile("dashboard"))


def button(page: Page, name):
    # Matches "Save" and also "general.save", which the demo shows when labels fail to load
    return page.get_by_role("button", name=re.compile(name, re.I))


def wait_for_loader(page: Page):
    expect(page.locator(".oxd-form-loader")).to_have_count(0)


def new_name():
    return "Qa" + "".join(chr(ord("a") + int(c, 16)) for c in uuid.uuid4().hex[:8])


def open_add_employee(page: Page):
    page.goto(f"{BASE}/pim/addEmployee")
    wait_for_loader(page)
    employee_id = page.locator("form input.oxd-input:not([name])").first  # no label text needed
    expect(employee_id).not_to_have_value("")
    employee_id.fill(str(uuid.uuid4().int)[:8])


def add_employee(page: Page):
    last = new_name()
    open_add_employee(page)
    page.fill("input[name='firstName']", "Test")
    page.fill("input[name='lastName']", last)
    button(page, "Save").click()
    expect(page).to_have_url(re.compile("viewPersonalDetails"))
    wait_for_loader(page)
    return last


def search(page: Page, name):
    page.goto(f"{BASE}/pim/viewEmployeeList")
    wait_for_loader(page)
    page.get_by_placeholder("Type for hints...").first.fill(name)
    page.wait_for_timeout(2000)  # let the suggestion list finish
    button(page, "Search").click()
    page.wait_for_timeout(2000)


def row(page: Page, name):
    return page.locator(".oxd-table-card").filter(has_text=name)


def logout(page: Page):
    page.click(".oxd-userdropdown-tab")
    page.get_by_role("menuitem", name="Logout").click()


def test_tc01_add_employee(page: Page):
    login(page)
    add_employee(page)


def test_tc02_no_last_name(page: Page):
    login(page)
    open_add_employee(page)
    page.fill("input[name='firstName']", "Test")
    button(page, "Save").click()
    expect(page.get_by_text("Required")).to_be_visible()


def test_tc03_search_employee(page: Page):
    login(page)
    last = add_employee(page)
    search(page, last)
    expect(row(page, last)).to_have_count(1)


def test_tc04_back_after_logout(page: Page):
    login(page)
    page.goto(f"{BASE}/pim/viewEmployeeList")
    logout(page)
    expect(page).to_have_url(re.compile("auth/login"))
    page.go_back()
    page.reload()
    expect(page).to_have_url(re.compile("auth/login"))


def test_tc05_valid_login(page: Page):
    login(page)


def test_tc06_wrong_password(page: Page):
    submit_login(page, password="wrongpass")
    expect(page.get_by_text("Invalid credentials")).to_be_visible()


def test_tc07_empty_fields(page: Page):
    submit_login(page, "", "")
    expect(page.get_by_text("Required")).to_have_count(2)


def test_tc08_forgot_password_blank(page: Page):
    page.goto(f"{BASE}/auth/login")
    page.get_by_text("Forgot your password?").click()
    button(page, "reset").click()
    expect(page.get_by_text("Required")).to_be_visible()


def test_tc09_edit_name(page: Page):
    login(page)
    last = add_employee(page)
    field = page.locator("input[name='lastName']")
    expect(field).to_have_value(last)
    changed = last + "edit"
    field.fill(changed)
    button(page, "Save").first.click()
    expect(page.get_by_text("Successfully Updated")).to_be_visible()
    page.reload()
    expect(field).to_have_value(changed)


def test_tc10_search_missing_name(page: Page):
    login(page)
    search(page, new_name())
    expect(page.locator(".oxd-table-card")).to_have_count(0)
    expect(page.get_by_text("No Records Found").first).to_be_visible()


def test_tc11_cancel_add(page: Page):
    login(page)
    last = new_name()
    open_add_employee(page)
    page.fill("input[name='firstName']", "Test")
    page.fill("input[name='lastName']", last)
    button(page, "Cancel").click()
    search(page, last)
    expect(row(page, last)).to_have_count(0)


def test_tc12_delete_employee(page: Page):
    login(page)
    last = add_employee(page)
    search(page, last)
    row(page, last).locator("button:has(i.bi-trash)").click()
    button(page, "delete").click()
    expect(page.get_by_text("Successfully Deleted")).to_be_visible()
    search(page, last)
    expect(row(page, last)).to_have_count(0)


def test_tc13_logout(page: Page):
    login(page)
    logout(page)
    expect(page).to_have_url(re.compile("auth/login"))
