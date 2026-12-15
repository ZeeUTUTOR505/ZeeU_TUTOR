
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager

# List of Streamlit apps
STREAMLIT_APPS = [
    "https://zeeututor.streamlit.app/",
    "https://zeeututor2.streamlit.app/",
    "https://zeeututor3.streamlit.app/",
    "https://zeeututor.streamlit.app/",
    "https://zeeututor2.streamlit.app/",
    "https://zeeututor3.streamlit.app/",
]


def main():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    results = {
        "success": [],
        "failed": []
    }

    try:
        for index, url in enumerate(STREAMLIT_APPS, start=1):

            print(f"\n{'=' * 50}")
            print(f"Opening App {index}: {url}")

            try:
                driver.get(url)

                wait = WebDriverWait(driver, 20)

                wake_button_xpath = (
                    "//button[contains(., 'Yes, get this app back up')]"
                )

                try:
                    button = wait.until(
                        EC.element_to_be_clickable(
                            (By.XPATH, wake_button_xpath)
                        )
                    )

                    print("Wake-up button found. Clicking...")
                    button.click()

                    wait.until(
                        EC.invisibility_of_element_located(
                            (By.XPATH, wake_button_xpath)
                        )
                    )

                    print("SUCCESS: App is waking up.")

                except TimeoutException:
                    print("No wake-up button found. App assumed awake.")

                results["success"].append(url)

            except Exception as e:
                print(f"FAILED: {url}")
                print(f"Error: {e}")
                results["failed"].append(url)

    finally:
        driver.quit()

    print("\n========== SUMMARY ==========")
    print(f"Total apps: {len(STREAMLIT_APPS)}")
    print(f"Successful: {len(results['success'])}")
    print(f"Failed: {len(results['failed'])}")

    for url in results["failed"]:
        print(f"FAILED: {url}")


if __name__ == "__main__":
    main()
