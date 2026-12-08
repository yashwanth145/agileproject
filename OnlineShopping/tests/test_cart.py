"""Cart tests: add, quantity changes, remove, and the server total."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from tests.helpers import click, login_user, open_product, register_user, wait_for


def _login_and_add_novaphone(driver, base_url):
    email, password = register_user(driver, base_url)
    login_user(driver, base_url, email, password)
    open_product(driver, base_url, "NovaPhone")
    click(driver, driver.find_element(By.CSS_SELECTOR, "[data-testid='add-to-cart']"))
    wait_for(driver, (By.CSS_SELECTOR, "[data-testid='cart-qty']"))
    return email


def _quantity(driver):
    return driver.find_element(By.CSS_SELECTOR, "[data-testid='cart-qty']").get_attribute("value")


def test_add_to_cart(driver, base_url):
    _login_and_add_novaphone(driver, base_url)
    assert "/cart" in driver.current_url
    assert "NovaPhone X1" in driver.page_source
    assert "Added to cart." in driver.page_source
    assert _quantity(driver) == "1"


def test_increase_quantity(driver, base_url):
    _login_and_add_novaphone(driver, base_url)
    click(driver, driver.find_element(By.CSS_SELECTOR, ".btn-increase"))
    WebDriverWait(driver, 12).until(lambda browser: _quantity(browser) == "2")
    assert "Cart updated." in driver.page_source


def test_decrease_quantity(driver, base_url):
    _login_and_add_novaphone(driver, base_url)
    click(driver, driver.find_element(By.CSS_SELECTOR, ".btn-increase"))
    WebDriverWait(driver, 12).until(lambda browser: _quantity(browser) == "2")
    click(driver, driver.find_element(By.CSS_SELECTOR, ".btn-decrease"))
    WebDriverWait(driver, 12).until(lambda browser: _quantity(browser) == "1")


def test_remove_product(driver, base_url):
    _login_and_add_novaphone(driver, base_url)
    click(driver, driver.find_element(By.CSS_SELECTOR, "[data-testid='remove-item']"))
    wait_for(driver, (By.CSS_SELECTOR, "[data-testid='empty-cart']"))
    assert "Your cart is empty" in driver.page_source
    assert "Item removed from cart." in driver.page_source


def test_cart_total_calculation(driver, base_url):
    _login_and_add_novaphone(driver, base_url)
    assert driver.find_element(By.ID, "cart-total").text == "₹20,000"
    assert driver.find_element(By.CSS_SELECTOR, "[data-testid='line-subtotal']").text == "₹20,000"
    click(driver, driver.find_element(By.CSS_SELECTOR, ".btn-increase"))
    WebDriverWait(driver, 12).until(lambda browser: browser.find_element(By.ID, "cart-total").text == "₹40,000")
    assert driver.find_element(By.CSS_SELECTOR, "[data-testid='line-subtotal']").text == "₹40,000"
