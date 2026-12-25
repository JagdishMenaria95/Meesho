from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

PACKAGE = "com.meesho.supply"
SEARCH_TEXT = "Kids Clothes"
COLOR = "Beige"
CARD_ID = "https://images.meesho.com/images/widgets/LZRLC/bzhmy.jpg"

ROW_ID = f"{PACKAGE}:id/filter2_value_checkbox"
CHECKBOX_ID = f"{PACKAGE}:id/filter_checkbox"
FILTER_LIST_ID = f"{PACKAGE}:id/list_filter_values_recycler_view"
TAB_LAYOUT_ID = f"{PACKAGE}:id/tab_layout"

UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LOWER = "abcdefghijklmnopqrstuvwxyz"


def xp(expression):
    return (AppiumBy.XPATH, expression)


def _norm_text_eq(label):
    target = label.strip().lower()
    return f'translate(normalize-space(@text), "{UPPER}", "{LOWER}") = "{target}"'


def filter_checkbox(label):
    """Child CheckBox (holds @text and the real @checked state)."""
    return xp(
        f'//*[@resource-id="{FILTER_LIST_ID}"]'
        f'//android.widget.CheckBox[@resource-id="{CHECKBOX_ID}" and {_norm_text_eq(label)}]'
    )


def filter_row(label):
    """Clickable parent LinearLayout row wrapping that CheckBox."""
    return xp(
        f'//*[@resource-id="{FILTER_LIST_ID}"]'
        f'//android.widget.LinearLayout[@resource-id="{ROW_ID}"]'
        f'[android.widget.CheckBox[@resource-id="{CHECKBOX_ID}" and {_norm_text_eq(label)}]]'
    )


SEARCH = (AppiumBy.ID, f"{PACKAGE}:id/query_edit_text")
SUGGESTION = xp(f'(//android.widget.LinearLayout[@resource-id="{PACKAGE}:id/container"])[1]')
# Note: image URLs can change if Meesho updates the banner widget
CARD = xp(f'//*[@content-desc="{CARD_ID}" or @resource-id="{CARD_ID}"]')
FILTERS = (AppiumBy.ID, f"{PACKAGE}:id/all_filters_button")
COLOR_TAB = xp(f'//*[@resource-id="{TAB_LAYOUT_ID}"]//*[@content-desc="Color"]')
COLOR_OPTION = xp(
    f'//*[@resource-id="{PACKAGE}:id/filter2_value_pill"]'
    f'//*[@text="{COLOR}" or @content-desc="{COLOR}"]'
)
DONE = (AppiumBy.ID, f"{PACKAGE}:id/primary_cta")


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

    def type_text(name, locator, text):
        print("type:", name, "->", text)
        for attempt in range(2):
            try:
                el = wait.until(EC.element_to_be_clickable(locator))
                el.send_keys(text)
                return
            except StaleElementReferenceException:
                if attempt == 1:
                    raise

    def scroll_and_find(name, locator, max_swipes=10):
        size = driver.get_window_size()
        for attempt in range(max_swipes + 1):
            try:
                return WebDriverWait(driver, 2).until(EC.visibility_of_element_located(locator))
            except TimeoutException:
                if attempt == max_swipes:
                    break
                driver.execute_script(
                    "mobile: swipeGesture",
                    {
                        "left": int(size["width"] * 0.4),
                        "top": int(size["height"] * 0.3),
                        "width": int(size["width"] * 0.5),
                        "height": int(size["height"] * 0.4),
                        "direction": "up",  # Finger up = scroll list down
                        "percent": 0.7,
                    },
                )
        raise TimeoutException(f"Element '{name}' not found after {max_swipes} swipes: {locator}")

    def scroll_and_tap(name, locator, max_swipes=10):
        scroll_and_find(name, locator, max_swipes)
        tap(name, locator)

    def select_filter_if_unchecked(label, max_swipes=10):
        checkbox = scroll_and_find(label, filter_checkbox(label), max_swipes)
        if checkbox.get_attribute("checked") != "true":
            print("check:", label)
            tap(label, filter_row(label))
        else:
            print("already checked:", label)

    try:
        driver.terminate_app(PACKAGE)
        driver.activate_app(PACKAGE)

        tap("Search", SEARCH)
        type_text("Search input", SEARCH, SEARCH_TEXT)
        tap("Suggestion", SUGGESTION)
        tap("0-5 Years card", CARD)
        tap("Filters", FILTERS)

        select_filter_if_unchecked("Jeans")
        select_filter_if_unchecked("T-shirts")
        tap("Color tab", COLOR_TAB)
        tap("Color option", COLOR_OPTION)
        tap("Done", DONE)

        find(FILTERS)
        driver.save_screenshot("filtered_results.png")
        print("PASS")
    except Exception:
        try:
            driver.save_screenshot("failure.png")
        except Exception as screenshot_err:
            print(f"Failed to save failure screenshot: {screenshot_err}")
        raise
    finally:
        driver.quit()


if __name__ == "__main__":
    main()