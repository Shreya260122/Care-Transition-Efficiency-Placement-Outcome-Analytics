import os
import time

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

url = os.environ["APP_URL"]

opts = Options()
for arg in ["--headless=new", "--no-sandbox", "--disable-dev-shm-usage"]:
    opts.add_argument(arg)

driver = webdriver.Chrome(options=opts)
try:
    driver.get(url)
    try:
        button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(., 'get this app back up')]")
            )
        )
        button.click()
        print("App was asleep: wake-up button clicked")
    except Exception:
        print("No wake-up button found: app already awake")
    time.sleep(45)  # stay on the page so the visit counts as traffic
    print("Page title:", driver.title)
finally:
    driver.quit()
