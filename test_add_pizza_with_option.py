import logging
import allure
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


@allure.step("Открываем страницу пиццы '4 в 1'")
def open_pizza_page(page: Page):
    url = "https://pizzeria.skillbox.cc/product/%d0%bf%d0%b8%d1%86%d1%86%d0%b0-4-%d0%b2-1/"
    logger.info("Переход по URL %s", url)
    page.goto(url)
    expect(page.locator("h1.product_title")).to_have_text("Пицца «4 в 1»")


@allure.step("Выбираем сырный борт и добавляем пиццу в корзину")
def select_cheese_border_and_add_to_cart(page: Page):
    page.locator("select#board_pack").select_option(label="Сырный - 55.00 р.")
    logger.info("Выбран вариант: Сырный борт")
    page.locator("button.single_add_to_cart_button").click()
    expect(page.locator("div.woocommerce-message")).to_be_visible(timeout=10000)
    logger.info("Пицца добавлена в корзину")


@allure.step("Переход в корзину по кнопке в шапке")
def go_to_cart(page: Page):
    cart_button = page.locator("a.cart-contents.wcmenucart-contents")
    expect(cart_button).to_be_visible()
    cart_button.click()
    logger.info("Переход в корзину")


@allure.step("Проверяем, что корзина содержит пиццу с сырным бортом")
def verify_cart_contents(page: Page):
    cart_table = page.locator("table.shop_table.cart")
    product_name = cart_table.locator("td.product-name").first
    expect(product_name).to_contain_text('Пицца "4 в 1"')
    expect(product_name).to_contain_text("Сырный")
    logger.info("Корзина содержит пиццу с нужным бортом")

    qty_input = cart_table.locator("input.qty")
    expect(qty_input).to_be_visible()

    update_button = page.locator("button[name='update_cart']")
    expect(update_button).to_be_visible()


def test_cart_contains_pizza_with_cheese_border(page: Page):
    open_pizza_page(page)
    select_cheese_border_and_add_to_cart(page)
    go_to_cart(page)
    verify_cart_contents(page)
