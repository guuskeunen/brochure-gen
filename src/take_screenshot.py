from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

options = Options()
options.add_argument("--headless")  # Run browser without GUI
options.add_argument("--window-size=1280,1024")

driver = webdriver.Chrome(options=options)

try:
    # Step 1: Load your local React app
    driver.get("http://localhost:3000")

    # Step 2: Wait for React app to finish rendering
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "root"))  # Root element of React
    )

    # Step 3: Give extra time if needed for dynamic content
    time.sleep(2)

    # Step 4: Take screenshot
    driver.save_screenshot("react_app_screenshot.png")
    print("✅ Screenshot saved!")

finally:
    driver.quit()
