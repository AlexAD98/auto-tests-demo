import logging

import allure
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


@allure.title("Попытка применения невалидного промокода DC120")
def test_apply_invalid_coupon(page: Page, add_item_to_cart):
    with allure.step("Открываем корзину"):
        cart = page.locator("a.cart-contents")
        expect(cart).to_contain_text("₽", timeout=10000)
        cart.click()

    with allure.step("Пробуем применить невалидный промокод DC120"):
        logger.info("Ввод промокода DC120")
        page.locator("#coupon_code").fill("DC120")
        page.locator("button[name='apply_coupon']").click()

    with allure.step("Проверяем сообщение об ошибке"):
        error_notice = page.locator("ul.woocommerce-error")
        expect(error_notice).to_be_visible(timeout=5000)
        expect(error_notice).to_contain_text("Неверный купон.")
        logger.info("Промокод не принят — отображается сообщение об ошибке")

    with allure.step("Проверяем, что сумма не изменилась"):
        subtotal_text = page.locator(
            "tr.cart-subtotal .woocommerce-Price-amount"
        ).inner_text()
        total_text = page.locator(
            "tr.order-total .woocommerce-Price-amount"
        ).inner_text()

        def parse_price(text):
            return float(
                text.split("₽")[0]
                .replace(",", ".")
                .replace("−", "-")
                .replace("-", "")
                .strip()
            )

        subtotal = parse_price(subtotal_text)
        total = parse_price(total_text)

        logger.info(f"Subtotal: {subtotal}, Total: {total}")
        assert (
            abs(subtotal - total) < 0.01
        ), "Сумма изменилась, хотя промокод невалидный"
