"""Shared Selenium actions for the ShopEase tests."""

import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

PASSWORD = "TestPass1"


def unique_email():
    return f"selenium+{uuid.uuid4().hex[:12]}@shopease.test"


def wait_for(driver, locator, timeout=12):
    return WebDriverWait(driver, timeout).until(EC.presence_of_element_located(locator))


def wait_for_text(driver, text, timeout=12):
    WebDriverWait(driver, timeout).until(lambda browser: text in browser.page_source)
    return driver


def click(driver, element):
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
    try:
        element.click()
    except Exception:
        driver.execute_script("arguments[0].click();", element)


def fill(driver, name, value):
    element = driver.find_element(By.NAME, name)
    element.clear()
    element.send_keys(value)
    return element


def register_user(driver, base_url, name="Test Shopper", email=None, password=PASSWORD):
    email = email or unique_email()
    driver.get(base_url + "/register")
    wait_for(driver, (By.ID, "register-form"))
    fill(driver, "name", name)
    fill(driver, "email", email)
    fill(driver, "password", password)
    fill(driver, "confirm_password", password)
    click(driver, driver.find_element(By.ID, "register-submit"))
    wait_for_text(driver, "Registration successful. Please log in.")
    return email, password


def login_user(driver, base_url, email, password=PASSWORD):
    driver.get(base_url + "/login")
    wait_for(driver, (By.ID, "login-form"))
    fill(driver, "email", email)
    fill(driver, "password", password)
    click(driver, driver.find_element(By.ID, "login-submit"))
    wait_for(driver, (By.ID, "nav-logout"))


def open_product(driver, base_url, name="NovaPhone"):
    driver.get(base_url + "/products")
    wait_for(driver, (By.ID, "catalog-search"))
    search = driver.find_element(By.ID, "catalog-search")
    search.clear()
    search.send_keys(name)
    driver.find_element(By.ID, "catalog-search-form").submit()
    wait_for(driver, (By.CSS_SELECTOR, "[data-testid='product-card']"))
    click(driver, driver.find_element(By.CSS_SELECTOR, "[data-testid='view-details']"))
    wait_for(driver, (By.ID, "product-title"))
