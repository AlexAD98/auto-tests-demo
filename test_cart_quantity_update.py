import logging
import allure
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


@allure.step("Открываем страницу пиццы '4 в 1' и добавляем в корзину с сырным бортом")
def add_pizza_to_cart(page: Page):
    page.goto(
        "https://pizzeria.skillbox.cc/product/%d0%bf%d0%b8%d1%86%d1%86%d0%b0-4-%d0%b2-1/"
    )
    page.locator("select#board_pack").select_option(label="Сырный - 55.00 р.")
    page.locator("button.single_add_to_cart_button").click()
    logger.info("Пицца с сырным бортом добавлена в корзину")

    success = page.locator("div.woocommerce-message")
    expect(success).to_be_visible(timeout=10000)


@allure.step("Переходим в корзину")
def open_cart(page: Page):
    page.locator("a.cart-contents.wcmenucart-contents").click()
    logger.info("Переход в корзину")


@allure.step("Обновляем количество товара в корзине до {new_qty}")
def update_quantity(page: Page, new_qty: int):
    qty_input = page.locator("input.qty")
    qty_input.fill(str(new_qty))
    page.locator("button[name='update_cart']").click()
    logger.info(f"Количество обновлено до {new_qty}")

    update_msg = page.locator("div.woocommerce-message")
    expect(update_msg).to_be_visible(timeout=10000)
    expect(update_msg).to_contain_text("Cart updated.")
    expect(qty_input).to_have_value(str(new_qty))


def test_update_cart_quantity(page: Page):
    add_pizza_to_cart(page)
    open_cart(page)
    update_quantity(page, 2)
