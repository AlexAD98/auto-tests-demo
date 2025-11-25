import logging
import allure
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


@allure.title("Проверка валидации формы бонусной программы")
def test_bonus_form_validation(page: Page):
    with allure.step("Шаг 1: Открываем страницу бонусной программы"):
        page.goto("https://pizzeria.skillbox.cc/bonus")

    with allure.step("Шаг 2: Пытаемся отправить пустую форму"):
        page.locator('button[name="bonus"]').click()

    with allure.step("Шаг 3: Проверяем сообщения об ошибках при пустых полях"):
        error_block = page.locator("#bonus_content")
        expect(error_block).to_be_visible()
        expect(error_block).to_contain_text('Поле "Имя" обязательно для заполнения')
        expect(error_block).to_contain_text('Поле "Телефон" обязательно для заполнения')

    with allure.step("Шаг 4: Вводим имя, но оставляем неправильный номер телефона"):
        page.locator("#bonus_username").fill("Алексей")
        page.locator("#bonus_phone").fill("abc")
        page.locator('button[name="bonus"]').click()

    with allure.step("Шаг 5: Проверяем сообщение об ошибке валидации телефона"):
        error_block = page.locator("#bonus_content")
        expect(error_block).to_be_visible()
        expect(error_block).to_contain_text("Введен неверный формат телефона")

    with allure.step(
        "Шаг 6: Вводим недопустимо короткое имя (1 символ) и корректный телефон"
    ):
        page.locator("#bonus_username").fill("1")
        page.locator("#bonus_phone").fill("+79150000000")

        dialog_message = ""

        def handle_dialog(dialog):
            nonlocal dialog_message
            dialog_message = dialog.message
            logger.info(f"Получено сообщение: {dialog.message}")
            dialog.accept()

        page.once("dialog", handle_dialog)
        page.locator('button[name="bonus"]').click()

    with allure.step("Шаг 7: Убеждаемся, что форма не должна была быть принята"):
        assert (
            dialog_message == ""
        ), f"Форма не должна была быть принята с именем '1', но появилась алерт: {dialog_message}"
