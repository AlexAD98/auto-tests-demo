import logging
import allure
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


@allure.step("Открываем главную страницу и переходим в раздел десертов")
def go_to_desserts(page: Page):
    page.goto("https://pizzeria.skillbox.cc/")
    logger.info("Открыта главная страница")
    menu = page.locator("li.menu-item-has-children a", has_text="Меню")
    menu.hover()
    desserts = page.locator("li.menu-item a", has_text="Десерты")
    expect(desserts).to_be_visible()
    desserts.click()
    logger.info("Перешли в раздел 'Десерты'")


@allure.step("Устанавливаем фильтр по максимальной цене = 130₽")
def apply_price_filter(page: Page):
    page.evaluate(
        """
        () => {
            const maxInput = document.querySelector(
                '.price_slider_amount input#max_price'
            );
            if (maxInput) {
                maxInput.value = 130;
            }
        }
    """
    )
    apply_button = page.locator(
        "div.price_slider_amount >> button.button", has_text="Применить"
    )
    expect(apply_button).to_be_visible()
    apply_button.click()
    logger.info("Установлен фильтр по цене до 130₽")


@allure.step("Проверяем, что все отображаемые продукты стоят не более 135₽")
def verify_price_filter(page: Page):
    products = page.locator(".products .product")
    count = products.count()
    assert count > 0, "Нет товаров после фильтрации"
    logger.info("Найдено %s товаров после фильтра", count)

    for i in range(count):
        product = products.nth(i)
        price_text = product.locator(".price").inner_text()
        price_number = float(price_text.split("₽")[0].replace(",", ".").strip())
        logger.debug("Позиция %d: %.2f₽", i, price_number)
        assert price_number <= 135.0, f"Найден товар дороже 135₽: {price_number}"


@allure.step("Добавляем первый подходящий десерт в корзину")
def add_first_dessert(page: Page):
    first_product = page.locator(".products .product").first
    first_product.hover()
    add_button = first_product.locator("a.add_to_cart_button")
    expect(add_button).to_be_visible()
    add_button.click()
    logger.info("Первый десерт добавлен в корзину")


@allure.step("Проверяем, что корзина обновилась")
def check_cart(page: Page):
    cart = page.locator("a.cart-contents")
    expect(cart).to_contain_text("₽")
    logger.info("Корзина обновлена: %s", cart.inner_text())


def test_add_dessert_with_price_filter(page: Page):
    go_to_desserts(page)
    apply_price_filter(page)
    verify_price_filter(page)
    add_first_dessert(page)
    check_cart(page)
