import logging
import allure
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


@allure.step("Добавляем пиццу с сырным бортом в корзину")
def add_pizza_to_cart(page: Page):
    page.goto(
        "https://pizzeria.skillbox.cc/product/%d0%bf%d0%b8%d1%86%d1%86%d0%b0-4-%d0%b2-1/"
    )
    page.locator("select#board_pack").select_option(label="Сырный - 55.00 р.")
    page.locator("button.single_add_to_cart_button").click()
    logger.info("Пицца добавлена в корзину")
    expect(page.locator("div.woocommerce-message")).to_be_visible(timeout=10000)


@allure.step("Открываем корзину")
def open_cart(page: Page):
    page.locator("a.cart-contents.wcmenucart-contents").click()
    logger.info("Открыта корзина")


@allure.step("Удаляем товар из корзины")
def remove_item_from_cart(page: Page):
    remove_button = page.locator("td.product-remove a.remove")
    expect(remove_button).to_be_visible()
    remove_button.click()
    logger.info("Товар удалён из корзины")


@allure.step("Проверяем, что корзина пуста")
def check_cart_is_empty(page: Page):
    empty_text = page.locator("p.cart-empty")
    expect(empty_text).to_be_visible(timeout=10000)
    expect(empty_text).to_have_text("Корзина пуста.")
    logger.info("Корзина успешно очищена")


def test_remove_pizza_from_cart(page: Page):
    add_pizza_to_cart(page)
    open_cart(page)
    remove_item_from_cart(page)
    check_cart_is_empty(page)
