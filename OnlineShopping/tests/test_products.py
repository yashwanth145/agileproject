"""Catalog, search, category, price, and product detail tests."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from tests.helpers import click, open_product, wait_for


def _prices(driver):
    cards = driver.find_elements(By.CSS_SELECTOR, "[data-testid='product-card']")
    return [int(float(card.get_attribute("data-price"))) for card in cards]


def test_product_catalog_loading(driver, base_url):
    driver.get(base_url + "/products")
    wait_for(driver, (By.CSS_SELECTOR, "[data-testid='product-card']"))
    cards = driver.find_elements(By.CSS_SELECTOR, "[data-testid='product-card']")
    assert len(cards) >= 1
    assert "Add to Cart" in driver.page_source
    assert "View Details" in driver.page_source


def test_product_search(driver, base_url):
    driver.get(base_url + "/products")
    wait_for(driver, (By.ID, "catalog-search"))
    search = driver.find_element(By.ID, "catalog-search")
    search.clear()
    search.send_keys("NovaPhone")
    driver.find_element(By.ID, "catalog-search-form").submit()
    wait_for(driver, (By.CSS_SELECTOR, "[data-testid='product-card']"))
    cards = driver.find_elements(By.CSS_SELECTOR, "[data-testid='product-card']")
    assert len(cards) == 1
    assert "NovaPhone X1" in cards[0].text
    assert "Linen Everyday Shirt" not in driver.page_source


def test_category_filtering(driver, base_url):
    driver.get(base_url + "/products")
    wait_for(driver, (By.CSS_SELECTOR, "a[data-category='Electronics']"))
    click(driver, driver.find_element(By.CSS_SELECTOR, "a[data-category='Electronics']"))
    WebDriverWait(driver, 12).until(lambda browser: "category=Electronics" in browser.current_url)
    wait_for(driver, (By.CSS_SELECTOR, "[data-testid='product-card']"))
    categories = [
        element.text
        for element in driver.find_elements(By.CSS_SELECTOR, "[data-testid='product-category']")
    ]
    assert categories
    assert set(categories) == {"Electronics"}


def test_price_filter(driver, base_url):
    driver.get(base_url + "/products?max_price=2000")
    wait_for(driver, (By.CSS_SELECTOR, "[data-testid='product-card']"))
    prices = _prices(driver)
    assert prices
    assert max(prices) <= 2000
    assert "NovaPhone X1" not in driver.page_source


def test_sort_by_price(driver, base_url):
    driver.get(base_url + "/products?sort=price_asc")
    wait_for(driver, (By.CSS_SELECTOR, "[data-testid='product-card']"))
    prices = _prices(driver)
    assert len(prices) > 1
    assert prices == sorted(prices)


def test_product_details(driver, base_url):
    open_product(driver, base_url, "NovaPhone")
    title = driver.find_element(By.ID, "product-title").text
    assert title == "NovaPhone X1"
    assert "bright display" in driver.page_source
    assert driver.find_element(By.CSS_SELECTOR, "[data-testid='stock-status']").text
    assert driver.find_element(By.ID, "qty-input").get_attribute("value") == "1"
    assert driver.find_element(By.ID, "related-products")
