"""Automation Exercise practice tests, TC-01 to TC-13."""
import re
import uuid
import pytest
from playwright.sync_api import Page, expect

URL = "https://automationexercise.com"
PASSWORD = "PracticeOnly123"  # test password, not used anywhere else


@pytest.fixture(autouse=True)
def block_ads(page: Page):
    page.route(re.compile(r"googlesyndication|doubleclick|adservice"), lambda r: r.abort())


def new_email():
    return f"qa_{uuid.uuid4().hex[:10]}@example.com"


def start_signup(page: Page, email):
    page.goto(f"{URL}/login")
    page.fill("[data-qa='signup-name']", "Test Tester")
    page.fill("[data-qa='signup-email']", email)
    page.click("[data-qa='signup-button']")


def register(page: Page):
    email = new_email()
    start_signup(page, email)
    page.check("#id_gender1")
    for field, value in {"password": PASSWORD, "first_name": "Test", "last_name": "Tester",
                         "address": "Sample Street", "state": "Camarines Sur", "city": "Naga",
                         "zipcode": "4400", "mobile_number": "09000000000"}.items():
        page.fill(f"[data-qa='{field}']", value)
    page.select_option("[data-qa='country']", index=0)
    page.click("[data-qa='create-account']")
    expect(page.locator("[data-qa='account-created']")).to_be_visible()
    page.click("[data-qa='continue-button']")
    return email


def logout(page: Page):
    page.goto(f"{URL}/logout")


def login(page: Page, email, password=PASSWORD):
    page.goto(f"{URL}/login")
    page.fill("[data-qa='login-email']", email)
    page.fill("[data-qa='login-password']", password)
    page.click("[data-qa='login-button']")


def add_first_product(page: Page):
    page.goto(f"{URL}/products")
    page.locator(".features_items .productinfo a.add-to-cart").first.click()
    page.get_by_role("button", name="Continue Shopping").click()


def test_tc01_register_existing_email(page: Page):
    email = register(page)
    logout(page)
    start_signup(page, email)
    expect(page.get_by_text("Email Address already exist!")).to_be_visible()


def test_tc02_search_product(page: Page):
    page.goto(f"{URL}/products")
    page.fill("#search_product", "Blue Top")
    page.click("#submit_search")
    expect(page.locator(".features_items .productinfo p").first).to_contain_text("Blue Top")


def test_tc03_subscribe_invalid_email(page: Page):
    page.goto(URL)
    page.fill("#susbscribe_email", "testemail")  # the site spells the id this way
    page.click("#subscribe")
    assert not page.locator("#susbscribe_email").evaluate("e => e.checkValidity()")


def test_tc04_add_same_product_twice(page: Page):
    add_first_product(page)
    add_first_product(page)
    page.goto(f"{URL}/view_cart")
    expect(page.locator(".cart_quantity button")).to_have_text("2")


def test_tc05_register_new_account(page: Page):
    register(page)
    expect(page.get_by_text("Logged in as")).to_be_visible()


def test_tc06_valid_login(page: Page):
    email = register(page)
    logout(page)
    login(page, email)
    expect(page.get_by_text("Logged in as")).to_be_visible()


def test_tc07_wrong_password(page: Page):
    email = register(page)
    logout(page)
    login(page, email, "wrongpass")
    expect(page.get_by_text("Your email or password is incorrect!")).to_be_visible()


def test_tc08_logout(page: Page):
    register(page)
    page.click("a[href='/logout']")
    expect(page).to_have_url(re.compile("/login"))


def test_tc09_contact_us(page: Page):
    page.goto(f"{URL}/contact_us")
    page.wait_for_load_state("load")
    page.fill("[data-qa='name']", "Test Tester")
    page.fill("[data-qa='email']", new_email())
    page.fill("[data-qa='subject']", "Practice test")
    page.fill("[data-qa='message']", "This is a test message.")
    page.once("dialog", lambda d: d.accept())
    page.click("[data-qa='submit-button']")
    expect(page.locator(".status.alert-success")).to_be_visible()


def test_tc10_product_details(page: Page):
    page.goto(f"{URL}/product_details/1")
    info = page.locator(".product-information")
    expect(info.locator("h2")).to_be_visible()
    expect(info).to_contain_text("Rs.")
    expect(info).to_contain_text("Availability")


def test_tc11_remove_from_cart(page: Page):
    add_first_product(page)
    page.goto(f"{URL}/view_cart")
    page.click(".cart_quantity_delete")
    expect(page.locator("#empty_cart")).to_be_visible()


def test_tc12_checkout_without_login(page: Page):
    add_first_product(page)
    page.goto(f"{URL}/view_cart")
    page.click(".check_out")
    expect(page.get_by_text("Register / Login account to proceed")).to_be_visible()


def test_tc13_filter_by_category(page: Page):
    page.goto(f"{URL}/products")
    page.click("a[href='#Women']")
    page.click("a[href='/category_products/1']")
    expect(page.locator(".features_items h2.title")).to_contain_text("Women - Dress")
