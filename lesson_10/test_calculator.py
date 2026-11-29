import allure
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webdriver import WebDriver


class CalculatorPage:
    def __init__(self, driver: WebDriver) -> None:
        """Инициализация страницы калькулятора.

        :param driver: экземпляр веб-драйвера Selenium.
        """
        self.driver = driver
        self.wait = WebDriverWait(driver, 60)

    @allure.step("Открыть страницу калькулятора")
    def open(self) -> None:
        """Открывает страницу с медленным калькулятором.

        :return: None
        """
        self.driver.get(
            "https://bonigarcia.dev/selenium-webdriver-java/"
            "slow-calculator.html"
        )

    @allure.step("Установить задержку {delay_value} секунд")
    def set_delay(self, delay_value: int) -> None:
        """Устанавливает значение задержки вычислений.

        :param delay_value: количество секунд задержки.
        :return: None
        """
        delay_input = self.wait.until(
            EC.presence_of_element_located((By.ID, "delay"))
        )
        delay_input.clear()
        delay_input.send_keys(str(delay_value))

    @allure.step("Нажать кнопку '{button_text}'")
    def click_button(self, button_text: str) -> None:
        """Кликает по кнопке калькулятора.

        :param button_text: текст на кнопке.
        :return: None
        """
        button = self.wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, f"//span[text()='{button_text}']")
            )
        )
        button.click()

    @allure.step("Получить результат вычислений")
    def get_result(self) -> str:
        """Ожидает и возвращает результат вычислений.

        :return: строка с результатом (например, "15").
        """
        self.wait.until(
            EC.text_to_be_present_in_element(
                (By.CLASS_NAME, "screen"), "15"
            )
        )
        return self.driver.find_element(By.CLASS_NAME, "screen").text


@pytest.fixture
def driver() -> WebDriver:
    """Фикстура для запуска и закрытия браузера Chrome.

    :return: WebDriver
    """
    driver = webdriver.Chrome()
    driver.maximize_window()
    yield driver
    driver.quit()


@allure.feature("Медленный калькулятор")
@allure.severity(allure.severity_level.NORMAL)
@allure.title("Проверка сложения 7 + 8 с задержкой 45 секунд")
@allure.description("Тест проверяет корректность работы калькулятора.")
def test_slow_calculator(driver: WebDriver) -> None:
    """Тестовая функция для проверки работы калькулятора.

    :param driver: фикстура веб-драйвера.
    :return: None
    """
    calculator_page = CalculatorPage(driver)

    with allure.step("Подготовка калькулятора"):
        calculator_page.open()
        calculator_page.set_delay(45)

    with allure.step("Ввод выражения 7 + 8 ="):
        calculator_page.click_button("7")
        calculator_page.click_button("+")
        calculator_page.click_button("8")
        calculator_page.click_button("=")

    with allure.step("Проверка результата"):
        result = calculator_page.get_result()
        assert result == "15", (
            f"Ожидался результат 15, но получен {result}"
        )
