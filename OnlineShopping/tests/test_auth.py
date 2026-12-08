"""Authentication tests: register, duplicate email, login, invalid login, logout."""

from selenium.webdriver.common.by import By

from tests.helpers import PASSWORD, click, fill, login_user, register_user, unique_email, wait_for, wait_for_text


def test_successful_registration(driver, base_url):
    email = unique_email()
    register_user(driver, base_url, email=email)
    assert "/login" in driver.current_url
    assert "Registration successful. Please log in." in driver.page_source
    wait_for(driver, (By.ID, "login-form"))
    assert email.endswith("@shopease.test")


def test_duplicate_email_registration(driver, base_url):
    email, _password = register_user(driver, base_url)
    driver.get(base_url + "/register")
    wait_for(driver, (By.ID, "register-form"))
    fill(driver, "name", "Second Shopper")
    fill(driver, "email", email)
    fill(driver, "password", PASSWORD)
    fill(driver, "confirm_password", PASSWORD)
    click(driver, driver.find_element(By.ID, "register-submit"))
    wait_for_text(driver, "An account with this email already exists.")
    assert "/register" in driver.current_url


def test_valid_login(driver, base_url):
    email, password = register_user(driver, base_url, name="Test Shopper")
    login_user(driver, base_url, email, password)
    assert driver.find_element(By.ID, "nav-user").text == "Test Shopper"
    assert "Welcome back, Test." in driver.page_source


def test_invalid_login(driver, base_url):
    email, _password = register_user(driver, base_url)
    driver.get(base_url + "/login")
    wait_for(driver, (By.ID, "login-form"))
    fill(driver, "email", email)
    fill(driver, "password", "WrongPass1")
    click(driver, driver.find_element(By.ID, "login-submit"))
    wait_for_text(driver, "Invalid email or password.")
    assert "/login" in driver.current_url
    assert driver.find_elements(By.ID, "nav-logout") == []


def test_logout(driver, base_url):
    email, password = register_user(driver, base_url)
    login_user(driver, base_url, email, password)
    click(driver, driver.find_element(By.ID, "nav-logout"))
    wait_for_text(driver, "You have been logged out.")
    wait_for(driver, (By.ID, "nav-login"))
    assert driver.find_elements(By.ID, "nav-logout") == []
