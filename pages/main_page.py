import allure
from selenium.common.exceptions import StaleElementReferenceException
from pages.base_page import BasePage
from locators import *
from helpers import *


class MainPage(BasePage):

    @allure.step('Клик по "Личный кабинет"')
    def go_to_account(self):
        self.click_modal(Locators.ACCOUNT_BTN)
        self.wait_for_any_locator((Locators.PROFILE_LINK, Locators.LOGIN_BTN))

    @allure.step('Клик по "Лента заказов"')
    def go_to_feed(self):
        self.click_modal(Locators.FEED_TAB)
        self.wait_element(Locators.FEED_TITLE)

    @allure.step('Клик по "Конструктор"')
    def go_to_constructo(self):
        self.click(Locators.CONSTRUCTOR_TAB)
        self.wait_element(Locators.BURGER_TITLE)

    @allure.step('Получить значение счетчика заказов')
    def get_counter_value(self, locator):
        raw_counter_value = self.get_text(locator)
        counter_value = parse_counter_value(raw_counter_value)
        if counter_value is None:
            raise ValueError(f"Counter value is not numeric: {raw_counter_value!r}")
        return counter_value

    @allure.step('Ожидать увеличения счетчика заказов')
    def wait_counter_increase(self, locator, previous_value, timeout=120):
        previous_counter = int(previous_value)

        def counter_increased():
            try:
                element = self.find_element(locator)
                current_counter = parse_counter_value(element.text)
            except StaleElementReferenceException:
                return False

            if current_counter is None:
                return False
            if current_counter > previous_counter:
                return current_counter
            return False

        return self.wait_for_condition(counter_increased, timeout=timeout, poll_frequency=0.5)

    @allure.step('Получить номера заказов в колонке "В работе"')
    def get_in_progress_orders(self):
        self.wait_element(Locators.IN_PROGRESS)
        return [
            element.text.strip()
            for element in self.find_elements(Locators.IN_PROGRESS)
            if element.text.strip()
        ]

    @allure.step('Ожидать появления заказа в колонке "В работе"')
    def wait_order_in_progress(self, order_number, timeout=60):
        expected_number = str(order_number).strip()

        def current_numbers():
            return [
                element.text.strip()
                for element in self.find_elements(Locators.IN_PROGRESS)
                if element.text.strip()
            ]

        def normalize(number):
            return number.lstrip('0') or '0'

        matched_numbers = []

        def condition():
            numbers = current_numbers()
            matched_numbers[:] = numbers
            return any(
                order_numbers_match(expected_number, current_number)
                for current_number in numbers
            )

        self.wait_for_condition(
            condition,
            timeout=timeout
        )
        return [normalize(number) for number in matched_numbers]

    @allure.step('Проверить наличие номера заказа в списке')
    def has_order_number(self, order_number, order_numbers):
        return any(
            order_numbers_match(order_number, current_number)
            for current_number in order_numbers
        )

    @allure.step('Добавить ингредиент в корзину')
    def add_ingredient(self, ingredient_locator):
        self.drag_drop(ingredient_locator, Locators.BASCET)
        counter_locator = get_ingredient_counter_locator(ingredient_locator)
        counter = self.wait_element(counter_locator)
        return counter.text

    @allure.step('Собрать бургер и оформить заказ')
    def make_order(self):
        self.drag_drop(Locators.BUN, Locators.BASCET)
        self.drag_drop(Locators.SAUCE, Locators.BASCET)
        self.click(Locators.ORDER_BTN)
        self.wait_element(Locators.ORDER_NUM)
        self.wait_text(Locators.ORDER_NUM, '9999')
        return self.get_text(Locators.ORDER_NUM)

    @allure.step('Открыть детали ингредиента')
    def open_ingredient_details(self):   
        self.click(Locators.BUN)
        return self.wait_element(Locators.ING_MODAL_TITLE)

    @allure.step('Закрыть модальное окно с деталями ингредиента')
    def close_details(self):
        self.click(Locators.ING_MODAL_CLOSE)
        self.wait_hide(Locators.ING_MODAL_CLOSE)

    @allure.step('Закрыть модальное окно с деталями заказа')
    def close_order(self):
        self.click(Locators.ORDER_MODAL_CLOSE)
        self.wait_hide(Locators.ORDER_MODAL_CLOSE)
