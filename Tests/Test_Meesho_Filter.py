import logging
from pickle import LIST
import re
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

PACKAGE = "com.meesho.supply"
SEARCH_TEXT = "Kids Cloths"
COLOR = "Beige"
SUGGESTION_XPATH = '(//android.widget.LinearLayout[@resource-id="com.meesho.supply:id/container"])[1]'
CARD_ID = 'https://images.meesho.com/images/widgets/LZRLC/bzhmy.jpg'
# JEANS_ID = ['com.meesho.supply:id/filter2_value_checkbox'][4]
JEANS_XPATH = (AppiumBy.XPATH, '(//*[@resource-id="com.meesho.supply:id/filter2_value_checkbox"])[4]')
TSHIRTS_XPATH = (AppiumBy.XPATH, '(//*[@resource-id="com.meesho.supply:id/filter2_value_checkbox"])[9]')

def xp(expression):
    return (AppiumBy.XPATH, expression)

# def ui(selector):
#     return(AppiumBy.ANDROID_CLASSCHAIN, f"New UiSelector().{selector}")

# def pick(xpath, fallback):
#     return (AppiumBy.XPATH, xpath) if xpath else fallback
# SEARCH = (AppiumBy.ID, f"{PACKAGE}:id/query_edit_text")
# SUGGESTION = pick(SUGGESTION_XPATH, ui('className("android.widget.TextView").textContains("kids")'))
# CARD = pick(CARD_ID, ui('descriptionContains("0-5")'))
# FILTERS = (AppiumBy.ID, f"{PACKAGE}:id/all_filters_button")
# JEANS = pick(JEANS_XPATH, ui('text("Jeans")'))
# TSHIRTS = pick(TSHIRTS_XPATH, ui('textMatches("(?i).*t-?shirts?.*")'))
# COLOR_TAB = ui('text("Color")')
# COLOR_OPTIONS = ui(f'text("{COLOR}")')
# DONE = ui('text("Done")')

SEARCH = (AppiumBy.ID, f"{PACKAGE}:id/query_edit_text")
SUGGESTION = xp(SUGGESTION_XPATH)
# CARD = xp(f'//*[@content-desc="{CARD_ID}" or @resource-id="{CARD_ID}"]')
FILTERS = (AppiumBy.ID, f"{PACKAGE}:id/all_filters_button")
JEANS = JEANS_XPATH
TSHIRT = TSHIRTS_XPATH
COLOR_TAB = xp('//*[@text="Color" or @content-desc="Color"]')
COLOR_OPTION = xp(f'//*[@text="{COLOR}"]')
DONE = xp('//*[@text="Done"]')

def main():
    options = UiAutomator2Options()
    options.no_reset = True
    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    wait = WebDriverWait(driver, 20)

    def find(locator):
        return wait.until(EC.visibility_of_element_located(locator))

    def tap(name, locator):
        print("tap:", name)
        wait.until(EC.element_to_be_clickable(locator)).click()

    def scroll_and_tap(name, locator):
        size = driver.get_window_size()
        for _ in range(10):
            try:
                WebDriverWait(driver, 2).until(EC.visibility_of_element_located(locator))
                break
            except TimeoutException:
                driver.execute_script("mobile: swipeGesture", {
                    "left": int(size["width"] * 0.4), 
                    "top": int(size["height"] * 0.3), 
                    "width": int(size["width"] * 0.5), 
                    "height": int(size["height"] * 0.4), 
                    "direction": "up", 
                    "percent": 0.7
                    })
        tap(name, locator)
    try:
        driver.terminate_app(PACKAGE)
        driver.activate_app(PACKAGE)
        tap("Search", SEARCH)
        find(SEARCH).send_keys(SEARCH_TEXT)
        tap("Suggesation", SUGGESTION)
        # tap("0-5 Years card", CARD)
        tap("Filters", FILTERS)
        tap("Jeans", JEANS)
        scroll_and_tap("T-Shirts", TSHIRT)
        tap("Color tab", COLOR_TAB)
        tap(COLOR, COLOR_OPTION)
        tap("Done", DONE)
        find(FILTERS)
        driver.save_screenshot("filtered_results.png")
        print("PASS")
    except Exception:
        driver.save_screenshot("failure.png")
        raise
    finally:
        driver.quit()

if __name__ == "__main__":
    main()   