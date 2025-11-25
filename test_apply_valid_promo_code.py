import logging

import allure
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


@allure.title("Применение корректного промокода GIVEMEHALYAVA")
def test_apply_valid_coupon(page: Page, add_item_to_cart):
    with allure.step("Открываем корзину"):
        cart = page.locator("a.cart-contents")
        expect(cart).to_contain_text("₽", timeout=10000)
        cart.click()

    with allure.step("Применяем промокод"):
        logger.info("Ввод промокода GIVEMEHALYAVA")
        page.locator("#coupon_code").fill("GIVEMEHALYAVA")
        page.locator("button[name='apply_coupon']").click()

    with allure.step("Проверяем корректность применения скидки 10%"):
        subtotal_text = page.locator(
            "tr.cart-subtotal .woocommerce-Price-amount"
        ).inner_text()
        discount_text = page.locator(
            "tr.cart-discount .woocommerce-Price-amount"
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
        discount = parse_price(discount_text)
        total = parse_price(total_text)

        logger.info(f"Subtotal: {subtotal}, Discount: {discount}, Total: {total}")

        expected_discount = round(subtotal * 0.10, 2)
        expected_total = round(subtotal - expected_discount, 2)

        assert (
            abs(discount - expected_discount) < 0.01
        ), f"Ожидалась скидка {expected_discount}, но получили {discount}"
        assert (
            abs(total - expected_total) < 0.01
        ), f"Ожидалась сумма {expected_total}, но получили {total}"
