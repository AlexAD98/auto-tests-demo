import logging
import time
import allure
import re
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


@allure.title("Применение корректного купона, но сервер возвращает 500")
def test_apply_valid_coupon_with_server_error(page: Page):
    with allure.step("Блокируем запрос на применение купона"):

        def fail_coupon_request(route, request):
            logger.warning(f">>> Прерываем запрос на применение купона: {request.url}")
            route.abort("failed")

        page.route(re.compile(r".*wc-ajax=apply_coupon"), fail_coupon_request)

    with allure.step("Открываем главную страницу и добавляем товар"):
        page.goto("https://pizzeria.skillbox.cc/")
        pizza = page.locator("li.slick-slide.slick-active").first
        item_img = pizza.locator(".item-img")
        item_img.hover()
        item_img.locator(".add_to_cart_button").click()

        cart = page.locator("a.cart-contents")
        expect(cart).to_contain_text("₽", timeout=10000)
        time.sleep(1.5)

    with allure.step("Открываем корзину"):
        cart.click()

    with allure.step("Пробуем применить промокод"):
        logger.info("Ввод промокода GIVEMEHALYAVA")
        page.locator("#coupon_code").fill("GIVEMEHALYAVA")
        page.locator("button[name='apply_coupon']").click()
        page.wait_for_timeout(3000)

    with allure.step("Анализируем поведение страницы"):
        # Проверяем, что сообщение об успешном применении НЕ появилось
        message = page.locator("div.woocommerce-message")
        if message.count() > 0:
            msg_text = message.inner_text()
            logger.info(f"Сообщение на странице: {msg_text}")
            assert (
                "успешно применён" not in msg_text.lower()
            ), "Купон не должен примениться при ошибке 500"
        else:
            logger.info("Сообщение об успешном применении купона не отображается — OK")

        # Проверяем, что сумма не изменилась
        subtotal_text = page.locator(
            "tr.cart-subtotal .woocommerce-Price-amount"
        ).inner_text()
        total_text = page.locator(
            "tr.order-total .woocommerce-Price-amount"
        ).inner_text()

        def parse(text):
            return float(
                text.split("₽")[0]
                .replace(",", ".")
                .replace("−", "-")
                .replace("-", "")
                .strip()
            )

        subtotal = parse(subtotal_text)
        total = parse(total_text)

        logger.info(f"Subtotal: {subtotal}, Total: {total}")
        assert (
            abs(subtotal - total) < 0.01
        ), "Сумма изменилась, несмотря на ошибку 500 от сервера"
