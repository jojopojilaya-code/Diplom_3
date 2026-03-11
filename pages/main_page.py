import allure
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.support.wait import WebDriverWait
from pages.base_page import BasePage
from locators import *
from helpers import *


class MainPage(BasePage):

    @staticmethod
    def _parse_counter_value(raw_value):
        digits = ''.join(char for char in str(raw_value) if char.isdigit())
        if not digits:
            return None
        return int(digits)

    @staticmethod
    def _digits_only(value):
        return ''.join(char for char in str(value) if char.isdigit())

    @classmethod
    def _order_numbers_match(cls, expected_number, actual_number):
        expected_digits = cls._digits_only(expected_number)
        actual_digits = cls._digits_only(actual_number)
        if not expected_digits or not actual_digits:
            return False
        return (
            actual_digits == expected_digits
            or actual_digits.lstrip('0') == expected_digits.lstrip('0')
        )

    @allure.step('Клик по "Личный кабинет"')
    def go_to_account(self):
        self.click_modal(Locators.ACCOUNT_BTN)
        WebDriverWait(self.driver, 30).until(
            lambda driver: driver.find_elements(*Locators.PROFILE_LINK) or driver.find_elements(*Locators.LOGIN_BTN)
        )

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
        counter_value = self._parse_counter_value(raw_counter_value)
        if counter_value is None:
            raise ValueError(f"Counter value is not numeric: {raw_counter_value!r}")
        return counter_value

    @allure.step('Ожидать увеличения счетчика заказов')
    def wait_counter_increase(self, locator, previous_value, timeout=120):
        previous_counter = int(previous_value)

        def counter_increased(driver):
            try:
                element = driver.find_element(*locator)
                current_counter = self._parse_counter_value(element.text)
            except StaleElementReferenceException:
                return False

            if current_counter is None:
                return False
            if current_counter > previous_counter:
                return current_counter
            return False

        return WebDriverWait(self.driver, timeout, poll_frequency=0.5).until(counter_increased)

    @allure.step('Получить номера заказов в колонке "В работе"')
    def get_in_progress_orders(self):
        self.wait_element(Locators.IN_PROGRESS)
        return [
            element.text.strip()
            for element in self.driver.find_elements(*Locators.IN_PROGRESS)
            if element.text.strip()
        ]

    @allure.step('Ожидать появления заказа в колонке "В работе"')
    def wait_order_in_progress(self, order_number, timeout=60):
        expected_number = str(order_number).strip()

        WebDriverWait(self.driver, timeout).until(
            lambda driver: any(
                self._order_numbers_match(expected_number, current_number)
                for current_number in [
                    element.text.strip()
                    for element in driver.find_elements(*Locators.IN_PROGRESS)
                    if element.text.strip()
                ]
            )
        )
        return [
            element.text.strip()
            for element in self.driver.find_elements(*Locators.IN_PROGRESS)
            if element.text.strip()
        ]

    @allure.step('Проверить наличие номера заказа в списке')
    def has_order_number(self, order_number, order_numbers):
        return any(
            self._order_numbers_match(order_number, current_number)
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
