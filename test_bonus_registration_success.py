import logging
import allure
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


@allure.title("Успешная регистрация в бонусной программе")
def test_bonus_registration_success(page: Page):
    with allure.step("Шаг 1: Открываем главную страницу сайта"):
        page.goto("https://pizzeria.skillbox.cc/")

    with allure.step("Шаг 2: Переходим на страницу бонусной программы"):
        page.locator("li#menu-item-363 > a", has_text="Бонусная программа").click()

    with allure.step("Шаг 3: Вводим корректные имя и телефон"):
        page.locator("#bonus_username").fill("Александр")
        page.locator("#bonus_phone").fill("+79150000000")

    with allure.step("Шаг 4: Отправляем форму регистрации и обрабатываем диалог"):
        dialog_message = ""

        def handle_dialog(dialog):
            nonlocal dialog_message
            dialog_message = dialog.message
            logger.info(f"Получено сообщение: {dialog.message}")
            dialog.accept()

        page.once("dialog", handle_dialog)
        page.locator('button[name="bonus"]').click()

        assert (
            "Заявка отправлена" in dialog_message
        ), f"Ожидалось сообщение об успешной регистрации, но получили: {dialog_message}"

    with allure.step("Шаг 5: Проверка финального текста после оформления карты"):
        page.wait_for_timeout(6000)  # ждём пока отработает setTimeout
        expect(page.locator("#bonus_main")).to_contain_text("Ваша карта оформлена!")
