import uuid
import logging
from datetime import date, timedelta

import allure
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.DEBUG,
    format="[%(levelname)s][%(asctime)s][%(name)s] %(message)s",
    handlers=[
        logging.StreamHandler(),  # INFO в консоль
        logging.FileHandler("test_debug.log", mode="w"),  # DEBUG в файл
    ],
)


@allure.title("Регистрация нового пользователя и оформление заказа")
def test_register_and_place_order(page: Page):
    random_username = f"user_{uuid.uuid4().hex[:10]}"[:20]
    random_email = f"u{uuid.uuid4().hex[:5]}@t.co"
    password = "Test1234!!"

    with allure.step("Шаг 1: Добавляем товар в корзину"):
        logger.info("Открываем главную страницу")
        page.goto("https://pizzeria.skillbox.cc/")
        menu = page.locator("li.menu-item-has-children a", has_text="Меню")
        menu.hover()
        desserts = page.locator("li.menu-item a", has_text="Десерты")
        desserts.click()
        logger.info("Добавляем первый десерт в корзину")
        product = page.locator(".products .product").first
        product.hover()
        product.locator("a.add_to_cart_button").click()
        cart = page.locator("a.cart-contents")
        expect(cart).to_contain_text("₽", timeout=10000)
        cart.click()

    with allure.step("Шаг 2: Переход к оплате"):
        checkout_button = page.locator("a.checkout-button")
        expect(checkout_button).to_be_visible()
        checkout_button.click()

    with allure.step("Шаг 3: Ожидание предложения авторизоваться"):
        expect(
            page.locator("div.woocommerce-info", has_text="Авторизуйтесь")
        ).to_be_visible(timeout=10000)

    with allure.step("Шаг 4–6: Регистрация нового пользователя"):
        page.locator("a", has_text="Войти").click()
        page.locator("button", has_text="Зарегистрироваться").click()
        logger.info(
            f"Регистрируемся с именем: {random_username}, email: {random_email}"
        )
        page.locator("#reg_username").fill(random_username)
        page.locator("#reg_email").fill(random_email)
        page.locator("#reg_password").fill(password)
        page.locator("button", has_text="Зарегистрироваться").click()

    with allure.step("Шаг 7: Проверка успешной регистрации"):
        expect(page.locator("div.content-page")).to_contain_text(
            "Регистрация завершена", timeout=10000
        )

    with allure.step("Шаг 8: Проверка, что кнопка 'Войти' изменилась на 'Выйти'"):
        expect(page.locator("div.login-woocommerce a.logout")).to_have_text(
            "Выйти", timeout=10000
        )

    with allure.step("Шаг 9: Переход в корзину и повторное оформление"):
        cart = page.locator("a.cart-contents")
        expect(cart).to_contain_text("₽", timeout=10000)
        cart.click()
        checkout_button = page.locator("a.checkout-button")
        expect(checkout_button).to_be_visible()
        checkout_button.click()

    with allure.step("Шаг 10: Заполнение формы заказа"):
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

    with allure.step("Шаг 11: Подтверждение заказа"):
        page.locator("#place_order").click()

    with allure.step("Шаг 12: Проверка, что заказ оформлен"):
        confirmation = page.locator("div.woocommerce-order")
        expect(confirmation).to_be_visible(timeout=10000)
        expect(confirmation.locator("p.woocommerce-notice")).to_contain_text(
            "Ваш заказ был получен"
        )
        expect(
            confirmation.locator("li.woocommerce-order-overview__email")
        ).to_contain_text(random_email)
        expect(
            confirmation.locator("li.woocommerce-order-overview__total")
        ).to_contain_text("115,00")
        expect(
            confirmation.locator("li.woocommerce-order-overview__payment-method")
        ).to_contain_text("Оплата при доставке")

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
            "Булочка с корицей"
        )
        expect(confirmation.locator("table.order_details")).to_contain_text(
            "Позвоните за 30 минут до доставки."
        )
