import logging
import allure
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


@allure.step("Открываем главную страницу и кликаем на первую пиццу в слайдере")
def open_first_pizza_from_slider(page: Page) -> str:
    page.goto("http://pizzeria.skillbox.cc/")
    pizza = page.locator("li.slick-slide.slick-active").first
    link = pizza.locator("a").first
    href = link.get_attribute("href")
    logger.info(f"Кликаем по пицце со ссылкой: {href}")
    link.click()
    return href


@allure.step("Проверяем, что открыта страница пиццы")
def check_product_page_opened(page: Page, expected_url: str):
    expect(page).to_have_url(expected_url)
    logger.info("Открыта ожидаемая страница пиццы")

    title = page.locator("h1.product_title")
    expect(title).to_be_visible()
    logger.info("Заголовок пиццы найден")

    button = page.locator(".single_add_to_cart_button")
    expect(button).to_be_visible()
    logger.info("Кнопка добавления в корзину отображается")


def test_open_pizza_detail_page(page: Page):
    href = open_first_pizza_from_slider(page)
    check_product_page_opened(page, href)
