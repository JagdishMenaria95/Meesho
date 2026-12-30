from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


APP_PACKAGE = "com.zillout.zilloutmerchant"
USER_FIELD = (AppiumBy.XPATH, "//android.widget.ScrollView/android.widget.EditText[1]")
PASS_FIELD = (AppiumBy.XPATH, "//android.widget.ScrollView/android.widget.EditText[2]")
LOGIN_BUTTON = (AppiumBy.XPATH, '//android.widget.TextView[@text="Login"]')




def main():
    username = input("Username: ")
    password = input("Password: ")


    options = UiAutomator2Options()
    options.no_reset = True
    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    wait = WebDriverWait(driver, 20)


    def type_into(locator, value):
        field = wait.until(EC.element_to_be_clickable(locator))
        field.click()
        field.clear()
        field.send_keys(value)


    try:
        if APP_PACKAGE:
            driver.terminate_app(APP_PACKAGE)
            driver.activate_app(APP_PACKAGE)


        type_into(USER_FIELD, username)
        type_into(PASS_FIELD, password)
        if driver.is_keyboard_shown():
            driver.hide_keyboard()


        wait.until(EC.element_to_be_clickable(LOGIN_BUTTON)).click()
        wait.until(EC.invisibility_of_element_located(LOGIN_BUTTON))
        driver.save_screenshot("after_login.png")
        print("PASS: login screen closed")
    except Exception:
        driver.save_screenshot("login_failure.png")
        raise
    finally:
        if APP_PACKAGE:
            driver.terminate_app(APP_PACKAGE)
        driver.quit()




if __name__ == "__main__":
    main()