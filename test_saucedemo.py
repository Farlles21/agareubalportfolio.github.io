"""Sauce Demo practice tests, TC-01 to TC-13.
Some accounts are built with bugs, so a few of these tests may fail on purpose."""
import time
from playwright.sync_api import Page, expect

URL = "https://www.saucedemo.com"


def login(page: Page, username="standard_user", password="secret_sauce"):
    page.goto(URL)
    page.fill("#user-name", username)
    page.fill("#password", password)
    page.click("#login-button")


def error(page: Page):
    return page.locator("[data-test='error']")


def product_data(page: Page):
    expect(page.locator(".inventory_item")).to_have_count(6)
    return (page.locator(".inventory_item_name").all_inner_texts(),
            page.locator(".inventory_item_price").all_inner_texts(),
            [i.get_attribute("src") for i in page.locator(".inventory_item img").all()])


def prices(page: Page):
    return [float(t.strip("$")) for t in page.locator(".inventory_item_price").all_inner_texts()]


def sort_low_to_high(page: Page):
    page.select_option("[data-test='product-sort-container']", "lohi")
    assert prices(page) == sorted(prices(page)), "Products are not sorted by price"


def checkout(page: Page, first="Juan", last="Cruz", postal="4400"):
    page.click(".shopping_cart_link")
    page.click("#checkout")
    page.fill("#first-name", first)
    page.fill("#last-name", last)
    page.fill("#postal-code", postal)
    page.click("#continue")


def add_and_remove(page: Page):
    page.click("#add-to-cart-sauce-labs-backpack")
    page.click("#add-to-cart-sauce-labs-bike-light")
    page.click("#remove-sauce-labs-backpack")
    expect(page.locator(".shopping_cart_badge")).to_have_text("1")


def complete_order(page: Page):
    checkout(page)
    page.click("#finish")
    expect(page.locator(".complete-header")).to_contain_text("Thank you")


def test_tc01_valid_login(page: Page):
    login(page)
    expect(page.locator(".title")).to_have_text("Products")


def test_tc02_wrong_password(page: Page):
    login(page, password="wrongpass")
    expect(error(page)).to_contain_text("do not match")


def test_tc03_add_two_remove_one(page: Page):
    login(page)
    add_and_remove(page)


def test_tc04_blank_postal_code(page: Page):
    login(page)
    page.click("#add-to-cart-sauce-labs-backpack")
    checkout(page, postal="")
    expect(error(page)).to_contain_text("Postal Code is required")


def test_tc05_locked_out_user(page: Page):
    login(page, "locked_out_user")
    expect(error(page)).to_contain_text("locked out")


def test_tc06_problem_user(page: Page):
    login(page, "problem_user")
    images = product_data(page)[2]
    assert len(set(images)) == 6, "Products share the same picture"
    sort_low_to_high(page)
    add_and_remove(page)
    complete_order(page)


def test_tc07_loading_speed(page: Page):
    page.goto(URL)
    page.fill("#user-name", "performance_glitch_user")
    page.fill("#password", "secret_sauce")
    start = time.time()
    page.click("#login-button")
    expect(page.locator(".title")).to_have_text("Products", timeout=15000)
    seconds = time.time() - start
    assert seconds <= 3, f"Product list took {seconds:.1f} seconds"


def test_tc08_error_user_order(page: Page):
    login(page, "error_user")
    sort_low_to_high(page)
    add_and_remove(page)
    complete_order(page)


def test_tc09_visual_user(page: Page):
    login(page)
    normal = product_data(page)
    page.context.clear_cookies()
    login(page, "visual_user")
    assert product_data(page) == normal, "Names, prices or pictures differ from standard_user"


def test_tc10_empty_fields(page: Page):
    login(page, "", "")
    expect(error(page)).to_contain_text("Username is required")


def test_tc11_sort_by_price(page: Page):
    login(page)
    sort_low_to_high(page)


def test_tc12_complete_order(page: Page):
    login(page)
    page.click("#add-to-cart-sauce-labs-backpack")
    complete_order(page)


def test_tc13_logout(page: Page):
    login(page)
    page.click("#react-burger-menu-btn")
    page.click("#logout_sidebar_link")
    page.go_back()
    expect(page.locator(".inventory_item")).to_have_count(0)
