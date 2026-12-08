"""Checkout validation, order placement, confirmation, and order history."""

import re

from selenium.webdriver.common.by import By

from tests.helpers import click, fill, login_user, open_product, register_user, wait_for, wait_for_text


def _login_and_add(driver, base_url):
    email, password = register_user(driver, base_url, name="Test Shopper")
    login_user(driver, base_url, email, password)
    open_product(driver, base_url, "NovaPhone")
    click(driver, driver.find_element(By.CSS_SELECTOR, "[data-testid='add-to-cart']"))
    wait_for(driver, (By.ID, "cart-total"))
    return email


def _complete_checkout(driver, base_url):
    driver.get(base_url + "/checkout")
    wait_for(driver, (By.ID, "checkout-form"))
    fill(driver, "name", "Test Shopper")
    fill(driver, "phone", "9876543210")
    fill(driver, "address", "42 Lakeview Road")
    fill(driver, "city", "Bengaluru")
    fill(driver, "state", "Karnataka")
    fill(driver, "postal_code", "560001")
    click(driver, driver.find_element(By.ID, "place-order"))
    wait_for(driver, (By.ID, "order-number"))


def test_checkout_form_validation(driver, base_url):
    _login_and_add(driver, base_url)
    driver.get(base_url + "/checkout")
    wait_for(driver, (By.ID, "checkout-form"))
    name = driver.find_element(By.NAME, "name")
    driver.execute_script("arguments[0].value = '';", name)
    click(driver, driver.find_element(By.ID, "place-order"))
    wait_for_text(driver, "This field is required.")
    assert "/checkout" in driver.current_url or driver.find_element(By.ID, "checkout-form")
    assert driver.find_elements(By.ID, "order-number") == []


def test_successful_order_placement(driver, base_url):
    _login_and_add(driver, base_url)
    _complete_checkout(driver, base_url)
    order_number = driver.find_element(By.ID, "order-number").text.strip()
    assert re.fullmatch(r"SE[0-9A-F]+", order_number)
    assert "Order placed successfully." in driver.page_source
    assert "NovaPhone X1" in driver.page_source
    assert driver.find_element(By.ID, "order-total").text == "₹20,000"


def test_order_confirmation(driver, base_url):
    _login_and_add(driver, base_url)
    _complete_checkout(driver, base_url)
    assert "Your order is placed" in driver.page_source
    address = driver.find_element(By.ID, "delivery-address").text
    assert "42 Lakeview Road" in address
    assert "Bengaluru" in address
    assert "Karnataka" in address
    assert "560001" in address
    assert "Cash on Delivery" in driver.page_source
    assert driver.find_element(By.ID, "order-status").text == "Confirmed"
    assert driver.find_element(By.ID, "view-orders")


def test_order_history(driver, base_url):
    _login_and_add(driver, base_url)
    _complete_checkout(driver, base_url)
    order_number = driver.find_element(By.ID, "order-number").text.strip()
    click(driver, driver.find_element(By.ID, "view-orders"))
    wait_for(driver, (By.CSS_SELECTOR, "[data-testid='order-row']"))
    assert order_number in driver.page_source
    assert "Confirmed" in driver.page_source
    assert "NovaPhone X1" in driver.page_source
    assert "42 Lakeview Road" in driver.page_source
