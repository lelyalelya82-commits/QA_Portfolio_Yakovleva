
import allure
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webdriver import WebDriver


class LoginPage:
    def __init__(self, driver: WebDriver) -> None:
        """Инициализация страницы логина.

        :param driver: экземпляр веб-драйвера Selenium.
        """
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    @allure.step("Открыть главную страницу SauceDemo")
    def open(self) -> None:
        """Открывает страницу авторизации.

        :return: None
        """
        self.driver.get("https://www.saucedemo.com/")

    @allure.step("Авторизоваться с логином {username}")
    def login(self, username: str, password: str) -> None:
        """Выполняет вход в систему.

        :param username: имя пользователя.
        :param password: пароль.
        :return: None
        """
        self.wait.until(
            EC.presence_of_element_located((By.ID, "user-name"))
        ).send_keys(username)
        self.driver.find_element(By.ID, "password").send_keys(password)
        self.driver.find_element(By.ID, "login-button").click()


class MainPage:
    def __init__(self, driver: WebDriver) -> None:
        """Инициализация главной страницы.

        :param driver: экземпляр веб-драйвера Selenium.
        """
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    @allure.step("Добавить товар с ID '{item_id}' в корзину")
    def add_item_to_cart(self, item_id: str) -> None:
        """Добавляет товар в корзину по его ID.

        :param item_id: строковый идентификатор кнопки добавления.
        :return: None
        """
        self.wait.until(
            EC.element_to_be_clickable((By.ID, item_id))
        ).click()

    @allure.step("Перейти в корзину")
    def go_to_cart(self) -> None:
        """Кликает по иконке корзины.

        :return: None
        """
        self.wait.until(
            EC.element_to_be_clickable(
                (By.CLASS_NAME, "shopping_cart_link")
            )
        ).click()


class CartPage:
    def __init__(self, driver: WebDriver) -> None:
        """Инициализация страницы корзины.

        :param driver: экземпляр веб-драйвера Selenium.
        """
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    @allure.step("Нажать кнопку 'Checkout'")
    def checkout(self) -> None:
        """Переходит к оформлению заказа.

        :return: None
        """
        self.wait.until(
            EC.element_to_be_clickable((By.ID, "checkout"))
        ).click()


class CheckoutPage:
    def __init__(self, driver: WebDriver) -> None:
        """Инициализация страницы оформления заказа.

        :param driver: экземпляр веб-драйвера Selenium.
        """
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    @allure.step("Заполнить форму: {first_name} {last_name}")
    def fill_form(
        self, first_name: str, last_name: str, zip_code: str
    ) -> None:
        """Заполняет данные покупателя.

        :param first_name: имя.
        :param last_name: фамилия.
        :param zip_code: почтовый индекс.
        :return: None
        """
        self.wait.until(
            EC.presence_of_element_located((By.ID, "first-name"))
        ).send_keys(first_name)
        self.driver.find_element(
            By.ID, "last-name"
        ).send_keys(last_name)
        self.driver.find_element(
            By.ID, "postal-code"
        ).send_keys(zip_code)

    @allure.step("Нажать кнопку 'Continue'")
    def continue_to_overview(self) -> None:
        """Переходит к странице обзора заказа.

        :return: None
        """
        self.wait.until(
            EC.element_to_be_clickable((By.ID, "continue"))
        ).click()

    @allure.step("Получить итоговую сумму заказа")
    def get_total(self) -> str:
        """Возвращает текст с итоговой суммой.

        :return: строка с итоговой суммой.
        """
        total_element = self.wait.until(
            EC.presence_of_element_located(
                (By.CLASS_NAME, "summary_total_label")
            )
        )
        return total_element.text


@pytest.fixture
def driver() -> WebDriver:
    """Фикстура для запуска и закрытия браузера Firefox.

    :return: WebDriver
    """
    driver = webdriver.Firefox()
    driver.maximize_window()
    yield driver
    driver.quit()


@allure.feature("Покупка товаров")
@allure.severity(allure.severity_level.CRITICAL)
@allure.title("Проверка итоговой суммы при покупке трех товаров")
@allure.description("Тест проверяет итоговую сумму в корзине.")
def test_shop_total(driver: WebDriver) -> None:
    """Тестовая функция для проверки суммы в корзине.

    :param driver: фикстура веб-драйвера.
    :return: None
    """
    login_page = LoginPage(driver)
    main_page = MainPage(driver)
    cart_page = CartPage(driver)
    checkout_page = CheckoutPage(driver)

    with allure.step("Авторизация на сайте"):
        login_page.open()
        login_page.login("standard_user", "secret_sauce")

    with allure.step("Добавление товаров в корзину"):
        main_page.add_item_to_cart("add-to-cart-sauce-labs-backpack")
        main_page.add_item_to_cart("add-to-cart-sauce-labs-bolt-t-shirt")
        main_page.add_item_to_cart("add-to-cart-sauce-labs-onesie")
        main_page.go_to_cart()

    with allure.step("Переход к оформлению заказа"):
        cart_page.checkout()

    with allure.step("Заполнение данных покупателя"):
        checkout_page.fill_form("Иван", "Петров", "123456")
        checkout_page.continue_to_overview()

    with allure.step("Проверка итоговой суммы"):
        total_text = checkout_page.get_total()
        expected_price = "$58.29"

        assert expected_price in total_text, (
            f"Ожидалась сумма {expected_price}, "
            f"но указано: {total_text}"
        )
