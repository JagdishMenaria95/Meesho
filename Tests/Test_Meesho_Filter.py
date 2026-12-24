import logging
import re
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

PACKAGE = "com.meesho.supply"
SEARCH_TEXT = "Kids Cloths"
COLOR = "Purple"
SUGGESTION_XPATH = "(//android.widget.LinearLayout[@resource-id="com.meesho.supply:id/container"])[1]"
CARD_ID = "https://images.meesho.com/images/widgets/LZRLC/bzhmy.jpg"
JEANS_XPATH = "(//androidx.recyclerview.widget.RecyclerView[@resource-id="com.meesho.supply:id/list_filter_values_recycler_view"]/android.widget.LinearLayout[@resource-id="com.meesho.supply:id/filter2_value_checkbox"])[4]"
TSHIRTS_XPATH = "(//androidx.recyclerview.widget.RecyclerView[@resource-id="com.meesho.supply:id/list_filter_values_recycler_view"]/android.widget.LinearLayout[@resource-id="com.meesho.supply:id/filter2_value_checkbox"])[9]"

def ui(selector):
    return(AppiumBy.ANDROID_CLASSCHAIN, f"New UiSelector().{selector}")

def pick(xpath, fallback):
    return (AppiumBy.XPATH, xpath) if xpath else fallback
SEARCH = (AppiumBy.ID, f"{PACKAGE}:id/query_edit_text")
SUGGESTION = pick(SUGGESTION_XPATH, ui('className("android.widget.TextView").textContains("kids")'))
CARD = pick(CARD_ID, ui('descriptionContains("0-5")'))
FILTERS = (AppiumBy.ID, f"{PACKAGE}:id/all_filters_button")
JEANS = pick(JEANS_XPATH, ui('text("Jeans")'))
TSHIRTS = pick(TSHIRTS_XPATH, ui('textMatches("(?i).*t-?shirts?.*")'))
COLOR_TAB = ui('text("Color")')
COLOR_OPTIONS = ui(f'text("{COLOR}")')
DONE = ui('text("Done")')

def main():
    options = UiAutomator2Options()
    options.no_reset = True
    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    wait = WebDriverWait(driver, 20)