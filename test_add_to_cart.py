import logging
import allure
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


@allure.step("Открываем главную страницу")
def open_main_page(page: Page):
    page.goto("http://pizzeria.skillbox.cc/")
    logger.info("Открыта главная страница")


@allure.step("Наводим на первую активную пиццу в слайдере")
def hover_on_first_slider_item(page: Page):
    pizza = page.locator("li.slick-slide.slick-active").first
    item_img = pizza.locator(".item-img")
    item_img.hover()
    logger.info("Наведен курсор на первую активную пиццу")
    return item_img


@allure.step("Добавляем пиццу в корзину")
def add_to_cart(item_img):
    add_button = item_img.locator(".add_to_cart_button")
    expect(add_button).to_be_visible()
    add_button.click()
    logger.info("Клик по кнопке 'В корзину'")


@allure.step("Проверяем, что сумма появилась в корзине")
def check_cart_has_sum(page: Page):
    cart = page.locator("a.cart-contents")
    expect(cart).to_contain_text("₽")
    logger.info("Корзина обновлена: %s", cart.inner_text())


def test_add_pizza_to_cart_from_slider(page: Page):
    open_main_page(page)
    item_img = hover_on_first_slider_item(page)
    add_to_cart(item_img)
    check_cart_has_sum(page)
