import logging
import time
from datetime import date, timedelta
import uuid
import allure
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


@allure.title("Промокод применяется только один раз на пользователя")
def test_coupon_applies_once(page: Page):
    random_username = f"user_{uuid.uuid4().hex[:10]}"[:20]
    random_email = f"u{uuid.uuid4().hex[:5]}@t.co"
    password = "Test1234!!"

    with allure.step("Шаг 1: Открываем сайт pizzeria.skillbox.cc"):
        logger.info("Открываем главную страницу")
        page.goto("https://pizzeria.skillbox.cc/")

    with allure.step("Шаг 2: Переход на страницу регистрации"):
        page.locator("a", has_text="Войти").click()
        page.locator("button", has_text="Зарегистрироваться").click()

    with allure.step("Шаг 3: Ввод регистрационных данных"):
        logger.info(
            f"Регистрируемся с именем: {random_username}, email: {random_email}"
        )
        page.locator("#reg_username").fill(random_username)
        page.locator("#reg_email").fill(random_email)
        page.locator("#reg_password").fill(password)

    with allure.step("Шаг 4: Подтверждение регистрации"):
        page.locator("button", has_text="Зарегистрироваться").click()

    with allure.step("Шаг 5: Проверка успешной регистрации"):
        expect(page.locator("div.content-page")).to_contain_text(
            "Регистрация завершена", timeout=10000
        )

    with allure.step("Шаг 6: Проверка, что кнопка 'Войти' изменилась на 'Выйти'"):
        expect(page.locator("div.login-woocommerce a.logout")).to_have_text(
            "Выйти", timeout=10000
        )

    with allure.step("Шаг 7: Переход на Главную"):
        page.locator(
            'a[href="http://pizzeria.skillbox.cc/"]', has_text="Главная"
        ).click()

    with allure.step("Шаг 8: Наводим курсор на пиццу и добавляем в корзину"):
        pizza = page.locator("li.slick-slide.slick-active").first
        item_img = pizza.locator(".item-img")
        item_img.hover()
        logger.info("Наведен курсор на первую активную пиццу")

        add_button = item_img.locator(".add_to_cart_button")
        expect(add_button).to_be_visible()
        add_button.click()
        logger.info("Клик по кнопке 'В корзину'")

        cart = page.locator("a.cart-contents")
        expect(cart).to_contain_text("₽")
        logger.info("Корзина обновлена: %s", cart.inner_text())
        time.sleep(2)

    with allure.step("Шаг 9: Открываем корзину"):
        cart = page.locator("a.cart-contents")
        expect(cart).to_contain_text("₽", timeout=10000)
        cart.click()

    with allure.step("Шаг 10: Применяем промокод"):
        logger.info("Ввод промокода GIVEMEHALYAVA")
        page.locator("#coupon_code").fill("GIVEMEHALYAVA")
        page.locator("button[name='apply_coupon']").click()

    with allure.step("Шаг 11: Проверяем корректность применения скидки 10%"):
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

    with allure.step("Шаг 12: Оформление заказа"):
        checkout_button = page.locator("a.checkout-button")
        expect(checkout_button).to_be_visible()
        checkout_button.click()

    with allure.step("Шаг 13: Заполнение формы заказа"):
        logger.info("Заполняем адрес и контактные данные")
        page.locator("#billing_first_name").fill("Андрей")
        page.locator("#billing_last_name").fill("Иванов")
        page.locator("#billing_address_1").fill("ул. Примерная, д. 1")
        page.locator("#billing_city").fill("Москва")
        page.locator("#billing_state").fill("Московская область")
        page.locator("#billing_postcode").fill("101000")
        page.locator("#billing_phone").fill("79001234567")
        page.locator("#billing_email").fill(random_email)

        tomorrow = date.today() + timedelta(days=1)
        page.locator("#order_date").fill(tomorrow.strftime("%Y-%m-%d"))

        page.locator("#order_comments").fill("Позвоните за 30 минут до доставки.")
        page.locator("input[name='payment_method'][value='cod']").check()
        page.locator("input#terms").check()

    with allure.step("Шаг 14: Подтверждение заказа"):
        page.locator("#place_order").click()

    with allure.step("Шаг 15: Проверка, что заказ оформлен"):
        confirmation = page.locator("div.woocommerce-order")
        expect(confirmation).to_be_visible(timeout=10000)

        expect(confirmation.locator("p.woocommerce-notice")).to_contain_text(
            "Ваш заказ был получен"
        )
        expect(
            confirmation.locator("li.woocommerce-order-overview__email")
        ).to_contain_text(random_email)
        expect(
            confirmation.locator("li.woocommerce-order-overview__payment-method")
        ).to_contain_text("Оплата при доставке")

        # Проверка, что сумма отображается корректно
        order_total_text = confirmation.locator(
            "li.woocommerce-order-overview__total"
        ).inner_text()
        logger.info(f"Итоговая сумма в заказе: {order_total_text}")
        assert (
            "₽" in order_total_text
        ), f"Ожидалась валюта '₽' в итоговой сумме, но получили: {order_total_text}"

        address = confirmation.locator("section.woocommerce-customer-details address")
        expect(address).to_contain_text("Андрей Иванов")
        expect(address).to_contain_text("ул. Примерная")
        expect(address).to_contain_text("Москва")
        expect(address).to_contain_text("Московская область")
        expect(address).to_contain_text("101000")

        expect(
            address.locator("p.woocommerce-customer-details--phone")
        ).to_contain_text("79001234567")
        expect(
            address.locator("p.woocommerce-customer-details--email")
        ).to_contain_text(random_email)

        expect(confirmation.locator("td.product-name")).to_contain_text(
            'Пицца "4 в 1" × 1'
        )
        expect(confirmation.locator("table.order_details")).to_contain_text(
            "Позвоните за 30 минут до доставки."
        )

    with allure.step("Шаг 16: Переход на Главную"):
        page.locator("li#menu-item-26 > a").click()

    with allure.step("Шаг 17: Наводим курсор на пиццу и добавляем в корзину"):
        pizza = page.locator("li.slick-slide.slick-active").first
        item_img = pizza.locator(".item-img")
        item_img.hover()
        logger.info("Наведен курсор на первую активную пиццу")

        add_button = item_img.locator(".add_to_cart_button")
        expect(add_button).to_be_visible()
        add_button.click()
        logger.info("Клик по кнопке 'В корзину'")

        cart = page.locator("a.cart-contents")
        expect(cart).to_contain_text("₽")
        logger.info("Корзина обновлена: %s", cart.inner_text())
        time.sleep(2)

    with allure.step("Шаг 18: Открываем корзину"):
        cart = page.locator("a.cart-contents")
        expect(cart).to_contain_text("₽", timeout=10000)
        cart.click()

    with allure.step(
        "Шаг 19: Применяем промокод повторно и убеждаемся,\
     что он не применяется повторно"
    ):
        logger.info("Повторный ввод промокода GIVEMEHALYAVA")
        page.locator("#coupon_code").fill("GIVEMEHALYAVA")
        page.locator("button[name='apply_coupon']").click()

    with allure.step("Шаг 20: Проверяем, что промокод не сработал повторно"):
        success_message = page.locator("div.woocommerce-message")
        if success_message.is_visible():
            msg_text = success_message.inner_text()
            logger.error(f"Промокод применился повторно: {msg_text}")
            assert False, "Промокод применился повторно — это ошибка"
        else:
            logger.info("Промокод не сработал повторно — корректное поведение")
