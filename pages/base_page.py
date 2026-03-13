import allure
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait


class BasePage:

    @allure.step('Получить и инициализировать драйвер')
    def __init__(self, driver):
        self.driver = driver

    @allure.step('Получить элемент с ожиданием')
    def wait_element(self, locator):
        WebDriverWait(self.driver, 30).until(EC.visibility_of_element_located(locator))
        return self.driver.find_element(*locator)

    @allure.step('Ожидать кликабельности, клик по элементу')
    def click(self, locator):
        browser = self.driver.name.lower()
        if browser == 'firefox':
            self.scroll_click(locator)
            return
        element = WebDriverWait(self.driver, 30).until(EC.element_to_be_clickable(locator))
        element.click()

    @allure.step('Клик по элементу')
    def click_modal(self, locator):
        self.click(locator)

    @allure.step('Получить текст элемента')
    def get_text(self, locator):
        return self.wait_element(locator).text

    @allure.step('Прокрутить страницу до элемента')
    def scroll_to(self, locator):
        element = self.wait_element(locator)
        try:
            ActionChains(self.driver).move_to_element(element).perform()
        except:
            self.driver.execute_script("arguments[0].scrollIntoView();", element)

    @allure.step('Прокрутить до элемента и кликнуть')
    def scroll_click(self, locator):
        try:
            element = WebDriverWait(self.driver, 30).until(EC.element_to_be_clickable(locator))
        except TimeoutException:
            element = self.wait_element(locator)
        self.scroll_to(locator)
        try:
            element.click()
        except:
            self.driver.execute_script("arguments[0].click();", element)
            
    @allure.step('Заполнить поле данными')
    def fill(self, locator, text):
        self.wait_element(locator).send_keys(text)

    @allure.step('Клик на элемент, закрытый модальным окном')
    def click_ff(self, locator):
        self.scroll_click(locator)

    @allure.step('Перетащить объект для Chrome')
    def drag_drop_chrome(self, from_locator, to_locator):
        element_from = self.wait_element(from_locator)
        element_to = self.wait_element(to_locator)
        actions = ActionChains(self.driver)
        actions.drag_and_drop(element_from, element_to).perform()

    @allure.step('Перетащить объект для Firefox')
    def drag_drop_ff(self, locator_from, locator_to):
        self.wait_element(locator_from)
        self.wait_element(locator_to)
        element_from = self.driver.find_element(*locator_from)
        element_to = self.driver.find_element(*locator_to)
        self.driver.execute_script("""
                   var source = arguments[0];
                   var target = arguments[1];
                   var evt = document.createEvent("DragEvent");
                   evt.initMouseEvent("dragstart", true, true, window, 0, 0, 0, 0, 0, false, false, false, false, 0, null);
                   source.dispatchEvent(evt);
                   evt = document.createEvent("DragEvent");
evt.initMouseEvent("dragenter", true, true, window, 0, 0, 0, 0, 0, false, false, false, false, 0, null);
                   target.dispatchEvent(evt);
                   evt = document.createEvent("DragEvent");
                   evt.initMouseEvent("dragover", true, true, window, 0, 0, 0, 0, 0, false, false, false, false, 0, null);
                   target.dispatchEvent(evt);
                   evt = document.createEvent("DragEvent");
                   evt.initMouseEvent("drop", true, true, window, 0, 0, 0, 0, 0, false, false, false, false, 0, null);
                   target.dispatchEvent(evt);
                   evt = document.createEvent("DragEvent");
                   evt.initMouseEvent("dragend", true, true, window, 0, 0, 0, 0, 0, false, false, false, false, 0, null);
                   source.dispatchEvent(evt);
               """, element_from, element_to)

    @allure.step('Перетащить объект (Chrome или Firefox)') 
    def drag_drop(self, locator_from, locator_to):
        browser = self.driver.name.lower()
        if browser == 'firefox':
            self.drag_drop_ff(locator_from, locator_to)
        else:
            self.drag_drop_chrome(locator_from, locator_to)

    @allure.step('Ожидать изменения текста')
    def wait_text_change(self, locator, initial_text):
        def predicate(driver):
            try:
                current = driver.find_element(*locator).text
                return current != initial_text
            except:
                return False
        return predicate 

    @allure.step('Ожидать скрытия элемента')
    def wait_hide(self, locator):
        WebDriverWait(self.driver, 50).until(EC.invisibility_of_element_located(locator))

    @allure.step('Ожидать появления текста')
    def wait_text(self, locator, text):
        WebDriverWait(self.driver, 50).until(self.wait_text_change(locator, text))

    @allure.step('Открыть страницу')
    def open_url(self, url):
        self.driver.get(url)

    @allure.step('Найти элемент')
    def find_element(self, locator):
        return self.driver.find_element(*locator)

    @allure.step('Найти элементы')
    def find_elements(self, locator):
        return self.driver.find_elements(*locator)

    @allure.step('Ожидать условие')
    def wait_for_condition(self, condition, timeout=30, poll_frequency=0.5):
        def wrapped(driver):
            return condition()
        return WebDriverWait(self.driver, timeout, poll_frequency=poll_frequency).until(wrapped)

    @allure.step('Ожидать появления локатора')
    def wait_for_any_locator(self, locators, timeout=30, poll_frequency=0.5):
        def condition():
            for locator in locators:
                if self.find_elements(locator):
                    return True
            return False
        return self.wait_for_condition(condition, timeout=timeout, poll_frequency=poll_frequency)

    @allure.step('Ожидать изменения URL')
    def wait_url_changes(self, url, timeout=30):
        WebDriverWait(self.driver, timeout).until(EC.url_changes(url))

    @allure.step('Ожидать, что URL не содержит текст')
    def wait_url_not_contains(self, text, timeout=30):
        WebDriverWait(self.driver, timeout).until(
            lambda driver: text not in driver.current_url
        )
