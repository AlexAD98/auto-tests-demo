import logging
import allure
from playwright.sync_api import Page

logger = logging.getLogger(__name__)


@allure.step("Переходим на главную страницу пиццерии")
def go_to_homepage(page: Page):
    page.goto("http://pizzeria.skillbox.cc/")
    logger.info("Открыта главная страница")


@allure.step("Проверяем, что в слайдере отображаются активные карточки пиццы")
def check_active_slider_items(page: Page):
    active_slides = page.locator("li.slick-slide.slick-active")
    active_slides.first.wait_for(state="attached")
    count = active_slides.count()
    logger.info(f"Найдено {count} активных слайдов в слайдере")
    assert count > 0, "Нет активных карточек пиццы в слайдере"


def test_slider_items_visible(page: Page):
    go_to_homepage(page)
    check_active_slider_items(page)
