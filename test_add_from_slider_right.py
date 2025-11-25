import logging
import allure
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.DEBUG,
    format="[%(levelname)s][%(asctime)s][%(name)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("test_debug.log", mode="a", encoding="utf-8"),
    ],
)


@allure.title("Добавление пиццы из второго активного элемента слайдера")
def test_add_pizza_from_slider_right(page: Page):
    with allure.step("Открываем главную страницу и наводим на первый слайдер"):
        page.goto("http://pizzeria.skillbox.cc/")
        logger.info("Открыта главная страница")
        sliders = page.locator("ul.new-prod-slide")
        slider = sliders.nth(0)
        slider.hover()
        logger.info("Наведен курсор на первый слайдер")

    with allure.step("Кликаем стрелку 'вправо' у первого слайдера"):
        next_arrow = page.locator("a.slick-next").nth(0)
        expect(next_arrow).to_be_visible()
        next_arrow.click()
        logger.info("Клик по стрелке 'вправо'")

    with allure.step("Наводим на вторую активную пиццу и добавляем её в корзину"):
        pizza = page.locator("li.slick-slide.slick-active").nth(1)
        item_img = pizza.locator(".item-img")
        item_img.hover()
        logger.info("Наведен курсор на вторую активную пиццу")

        add_to_cart_button = item_img.locator(".add_to_cart_button")
        expect(add_to_cart_button).to_be_visible()
        add_to_cart_button.click()
        logger.info("Пицца добавлена в корзину")

    with allure.step("Проверяем, что корзина обновилась"):
        cart = page.locator("a.cart-contents")
        expect(cart).to_contain_text("₽")
        logger.info("Корзина содержит сумму")
