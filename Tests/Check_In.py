import re
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

DEFAULT_NUMBER = "8005879400"
EXPECTED_COVER = 10000
EXPECTED_ENTRY = 500

def xp(path):
    return(AppiumBy.XPATH, path)

CUSTOMER = xp("//t02/android.view.View/android.view.View/android.view.View/android.view.View/android.view.View[1]/android.view.View[2]/android.view.View[1]/android.view.View[3]/android.view.View[2]")
NEW_ENTRY = (AppiumBy.ACCESSIBILITY_ID, "New Entry")
NUMBER_FIELD = xp("//android.widget.ScrollView/android.view.View[2]/android.widget.EditText")
DONE = xp('//android.widget.TextView[@text="Done"]')
SKIP = xp("//android.widget.ScrollView/android.view.View[2]/android.widget.Button")
ADD_STAG = xp("//android.widget.ScrollView/android.view.View[1]/android.view.View[3]/android.widget.Button")
ADD_LADIES = xp("//android.widget.ScrollView/android.view.View[2]/android.view.View[3]/android.widget.Button")
PROCEED = xp("//t02/android.view.View/android.view.View/android.view.View/android.view.View[1]/android.view.View[1]/android.view.View/android.view.View")
COVER_5000 = xp("//android.widget.ScrollView/android.view.View[6]/android.widget.Button")
ENTRY_500 = xp("//android.widget.ScrollView/android.view.View[10]/android.widget.Button")
PAYMENT_MODE = xp("//t02/android.view.View/android.view.View/android.view.View/android.view.View[1]/android.view.View[1]/android.view.View/android.view.View")
CASH = xp("//android.widget.ScrollView/android.view.View[2]/android.widget.Button")
COLLECT = xp("//t02/android.view.View/android.view.View/android.view.View/android.view.View[1]/android.view.View[1]/android.view.View/android.view.View")
ALLOCATE = xp("//t02/android.view.View/android.view.View/android.view.View/android.view.View[1]/android.view.View[1]/android.view.View/android.view.View")
CHECK_IN = xp("//android.widget.ScrollView/android.view.View[2]/android.widget.Button")
NOT_ALLOCATED = xp("//t02/android.view.View/android.view.View/android.view.View[1]/android.view.View/android.view.View[1]/android.view.View[2]/android.view.View[2]/android.view.View/android.view.View[2]/android.view.View/android.view.View[2]")
COVER_VALUE = xp('//*[@text = "Cover Amount"]/preceding-sibling::android.wigit.Textview[1]')
ENTRY_VALUE = xp('//*[@text = "Entry Amount"]/preceding-sibling::android.wigit.Textview[1]')

def main():
    number = (input(f"Number [{DEFAULT_NUMBER}]: ").strip() or DEFAULT_NUMBER)
    assert number.isdigit() and len(number) == 10, "Enter 10 Digits"

    options = UiAutomator2Options()
    options.no_reset = True
    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    wait = WebDriverWait(driver, 20)

    def find(locator):
        return wait.until(EC.visibility_of_element_located(locator))

    def tap(name, locator):
        print("Tap:", name)
        wait.until(EC.element_to_be_clickable(locator)).click()

    def visible(locator, seconds=5):
        try:
            WebDriverWait(driver, seconds).until(
                EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def check_amount(name, locator, expected):
        text = find(locator).text
        actual = int(re.sub(r"\D","", text) or 0)
        assert actual == expected, f"{name}: expected {expected}, got {text!r}"
        print("OK:", name, text)
    try:
        tap("Customers", CUSTOMER)
        tap("New Entry", NEW_ENTRY)
        tap("Number Field", NUMBER_FIELD)
        find(NUMBER_FIELD).send_keys(number)
        if driver.is_keyboard_shown():
            driver.hide_keyboard()
        tap("Done", DONE)
        if driver.is_keyboard_shown():
            driver.hide_keyboard()
        ## SKIP_TEXT = xp('//*[contains(@text,"Skip OTP")]')
        SKIP_TEXT = xp('//android.widget.TextView[@text="Skip OTP"]')
        wait.until(EC.presence_of_element_located(SKIP_TEXT))
        tap("Skip", SKIP_TEXT)
        tap("Stag +", ADD_STAG)
        tap("Ladies +", ADD_LADIES)
        tap("Proceed", PROCEED)
        tap("Cover +5000 (1)", COVER_5000)
        tap("Cover +5000 (2)", COVER_5000)
        tap("Entry +500", ENTRY_500)
        tap("Select Payment Mode", PAYMENT_MODE)
        tap("Cash", CASH)
        tap("Collect Money & Review", COLLECT)
        check_amount("Cover", COVER_VALUE, EXPECTED_COVER)
        check_amount("Entry", ENTRY_VALUE, EXPECTED_ENTRY)
        driver.save_screenshot("Review.png")
        tap("Allocate Cover", ALLOCATE)
        wait.until(EC.invisibility_of_element_located(ALLOCATE))
        tap("Check In", CHECK_IN)
        
        for _ in range(3):
            if visible(CUSTOMER):
                break
            driver.back()
        tap("Customer tab", CUSTOMER)
        tap("Table Not Allocated", NOT_ALLOCATED)

        found = xp(f'//*[contains(translate(@text," "," "),"{number}")]')
        for _ in range(5):
            if visible(found):
                break
            size = driver.get_window_size()
            driver.execute_script("mobile: swipeGesture", {
                "left": int(size["width"] * 0.2),
                "top": int(size["height"] * 0.4),
                "width": int(size["width"] * 0.6),
                "height": int(size["height"] * 0.4),
                "direction": "up",
                "percent": 0.7,
            })
        assert driver.find_elements(*found), \
            f"{number} not found under Table Not Allocated"
        driver.save_screenshot("Table_Not_Allocated.png")
        print("PASS:", number, "Found Under Table Not Allocated")
    except Exception:
        driver.save_screenshot("Failure.png")
        raise
    finally:
        driver.quit()

if __name__ == "__main__":
    main()