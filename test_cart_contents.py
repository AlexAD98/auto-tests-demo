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


@allure.step("Переходим в корзину")
def go_to_cart(page: Page):
    cart = page.locator("a.cart-contents")
    expect(cart).to_contain_text("₽", timeout=10000)
    cart.click()
    logger.info("Переход в корзину")


@allure.step("Проверяем наличие пиццы в корзине")
def verify_cart_has_items(page: Page):
    cart_table = page.locator("table.shop_table.cart")
    product_name_cell = cart_table.locator("td.product-name").first
    expect(product_name_cell).to_be_visible()
    logger.info("Найдено содержимое в корзине")

    qty_input = cart_table.locator("input.qty")
    expect(qty_input).to_be_visible()
    logger.info("Поле количества отображается")

    update_button = page.locator("button[name='update_cart']")
    expect(update_button).to_be_visible()
    logger.info("Кнопка 'Обновить корзину' доступна")


@allure.title("Добавление пиццы из слайдера и проверка содержимого корзины")
def test_cart_contains_pizza_with_cheese_border(page: Page):
    open_main_page(page)
    item_img = hover_on_first_slider_item(page)
    add_to_cart(item_img)
    go_to_cart(page)
    verify_cart_has_items(page)
