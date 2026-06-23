#! python3
# -*- coding: utf-8 -*-
"""Naukri Daily Update - Automated profile and resume updater using Chrome."""

import io
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from random import choice, randint
from string import ascii_uppercase, digits
from typing import Optional, Tuple

from dotenv import load_dotenv
from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

# Load environment variables from .env file
load_dotenv()

# ============================================================================
# CONFIGURATION - Loaded from environment variables
# ============================================================================
ORIGINAL_RESUME_PATH = os.getenv("ORIGINAL_RESUME_PATH")
MODIFIED_RESUME_PATH = os.getenv("MODIFIED_RESUME_PATH")
NAUKRI_LOGIN_URL = os.getenv("NAUKRI_LOGIN_URL", "https://www.naukri.com/nlogin/login")
NAUKRI_PROFILE_URL = os.getenv("NAUKRI_PROFILE_URL", "https://www.naukri.com/mnjuser/profile")
USERNAME = os.getenv("NAUKRI_USERNAME")
PASSWORD = os.getenv("NAUKRI_PASSWORD")
MOBILE = os.getenv("NAUKRI_MOBILE")

# Optional settings with defaults
UPDATE_PDF = os.getenv("UPDATE_PDF", "False").lower() == "true"
HEADLESS = os.getenv("HEADLESS", "False").lower() == "true"
CHROME_PROFILE_DIR = os.getenv("CHROME_PROFILE_DIR", "./chrome_profile")

# ============================================================================
# CONSTANTS - Tune these values as needed
# ============================================================================
DEFAULT_IMPLICIT_WAIT = 5  # seconds
DEFAULT_EXPLICIT_WAIT = 15  # seconds
MAX_WAIT_TIMEOUT = 30  # seconds
SLEEP_SHORT = 1  # seconds
SLEEP_MEDIUM = 2  # seconds
SLEEP_LONG = 3  # seconds
SLEEP_EXTRA_LONG = 5  # seconds

# ============================================================================
# VALIDATION - Ensure required configuration is present
# ============================================================================
required_vars = {
    "NAUKRI_USERNAME": USERNAME,
    "NAUKRI_PASSWORD": PASSWORD,
    "NAUKRI_MOBILE": MOBILE,
    "ORIGINAL_RESUME_PATH": ORIGINAL_RESUME_PATH,
    "MODIFIED_RESUME_PATH": MODIFIED_RESUME_PATH,
}

missing_vars = [var for var, value in required_vars.items() if not value]
if missing_vars:
    print(f"ERROR: Missing required environment variables: {', '.join(missing_vars)}")
    print("Please create a .env file with your credentials. See .env.example for template.")
    sys.exit(1)

# Validate resume paths exist
if not Path(ORIGINAL_RESUME_PATH).exists():
    print(f"ERROR: Resume file not found at: {ORIGINAL_RESUME_PATH}")
    sys.exit(1)

# ============================================================================
# LOGGING SETUP
# ============================================================================
logging.basicConfig(
    level=logging.INFO,
    filename="naukri.log",
    format="%(asctime)s    : %(message)s",
    filemode="a"  # Append mode instead of overwrite
)
# Uncomment to disable logging:
# logging.disable(logging.CRITICAL)

# Suppress Selenium/WebDriver verbose logs
os.environ["WDM_LOCAL"] = "1"
os.environ["WDM_LOG_LEVEL"] = "0"


def log_msg(message: str) -> None:
    """Print to console and store to log with sensitive data redaction.

    Args:
        message: The message to log (credentials will be redacted)
    """
    sanitized = message
    # Redact credentials if they appear in logs
    sensitive_fields = [USERNAME, PASSWORD, MOBILE]
    for field in sensitive_fields:
        if field and field in sanitized:
            sanitized = sanitized.replace(field, "***REDACTED***")
    print(sanitized)
    logging.info(sanitized)


def catch(error: Exception) -> None:
    """Catch and log exceptions with line number details.

    Args:
        error: The exception that was caught
    """
    _, _, exc_tb = sys.exc_info()
    lineNo = str(exc_tb.tb_lineno) if exc_tb else "unknown"
    error_type = type(error).__name__
    msg = f"{error_type}: {error} at Line {lineNo}."
    print(msg)
    logging.error(msg)


def get_obj(locator_type: str) -> str:
    """Map locator type strings to Selenium By constants.

    Args:
        locator_type: Type of locator (ID, NAME, XPATH, TAG, CLASS, CSS, LINKTEXT)

    Returns:
        Selenium By constant for the locator type

    Raises:
        ValueError: If locator type is not supported
    """
    locator_map = {
        "ID": By.ID,
        "NAME": By.NAME,
        "XPATH": By.XPATH,
        "TAG": By.TAG_NAME,
        "CLASS": By.CLASS_NAME,
        "CSS": By.CSS_SELECTOR,
        "LINKTEXT": By.LINK_TEXT,
    }
    try:
        return locator_map[locator_type.upper()]
    except KeyError:
        raise ValueError(f"Unsupported locator type: {locator_type}. "
                        f"Supported types: {', '.join(locator_map.keys())}")


def get_element(driver: webdriver.Chrome, element_tag: str, locator: str = "ID") -> Optional[webdriver.remote.webelement.WebElement]:
    """Wait for element to be present and return it.

    Args:
        driver: Selenium WebDriver instance
        element_tag: Element identifier (ID, XPath, CSS selector, etc.)
        locator: Type of locator (default: ID)

    Returns:
        WebElement if found, None otherwise
    """
    try:
        def _get_element(_tag: str, _locator: str) -> Optional[webdriver.remote.webelement.WebElement]:
            _by = get_obj(_locator)
            if is_element_present(driver, _by, _tag):
                return WebDriverWait(driver, DEFAULT_EXPLICIT_WAIT).until(
                    lambda d: driver.find_element(_by, _tag)
                )
            return None

        element = _get_element(element_tag, locator.upper())
        if element:
            return element
        else:
            log_msg(f"Element not found with {locator}: {element_tag}")
            return None
    except TimeoutException:
        log_msg(f"Timeout waiting for element with {locator}: {element_tag}")
        return None
    except Exception as e:
        catch(e)
    return None


def is_element_present(driver: webdriver.Chrome, how: str, what: str) -> bool:
    """Check if an element is present in the DOM.

    Args:
        driver: Selenium WebDriver instance
        how: Locator strategy (By.ID, By.XPATH, etc.)
        what: Locator value

    Returns:
        True if element is present, False otherwise
    """
    try:
        driver.find_element(by=how, value=what)
        return True
    except NoSuchElementException:
        return False


def wait_till_element_present(
    driver: webdriver.Chrome,
    element_tag: str,
    locator: str = "ID",
    timeout: int = MAX_WAIT_TIMEOUT
) -> bool:
    """Wait until an element is present in the DOM.

    Args:
        driver: Selenium WebDriver instance
        element_tag: Element identifier
        locator: Type of locator (default: ID)
        timeout: Maximum seconds to wait (default: 30)

    Returns:
        True if element found within timeout, False otherwise
    """
    result = False
    driver.implicitly_wait(0)
    locator = locator.upper()

    for _ in range(timeout):
        time.sleep(0.99)
        try:
            if is_element_present(driver, get_obj(locator), element_tag):
                result = True
                break
        except Exception as e:
            log_msg(f"Exception in wait_till_element_present: {e}")
            pass

    if not result:
        log_msg(f"Element not found with {locator}: {element_tag}")
    driver.implicitly_wait(DEFAULT_IMPLICIT_WAIT)
    return result

def logout(driver: webdriver.Chrome) -> bool:
    """Logout from Naukri session.

    Args:
        driver: Selenium WebDriver instance

    Returns:
        True if logout successful, False otherwise
    """
    try:
        # -------- Drawer Menu XPaths --------
        drawer_xpaths = [
            f"//*[contains({ci('@class')}, 'drawer__icon')]",
            f"//div[contains({ci('@class')}, 'drawer')]"
        ]

        for xpath in drawer_xpaths:
            if is_element_present(driver, By.XPATH, xpath):
                try:
                    el = get_element(driver, xpath, locator="XPATH")
                    if el:
                        el.click()
                        time.sleep(SLEEP_SHORT)
                        log_msg("Drawer menu opened")
                        break
                except Exception as e:
                    log_msg(f"Drawer open failed ({xpath}): {e}")
                    continue

        # -------- Logout XPaths --------
        logout_xpaths = [
            "//a[@data-type='logoutLink']",
            f"//a[contains({ci('@class')}, 'list-cta') and contains({ci('@title')}, 'logout')]",
            f"//a[contains({ci('@class')}, 'logout')]",
            f"//a[contains({ci('@href')}, 'logout')]",
            f"//*[contains({ci('text()')}, 'logout')]",
            f"//*[contains({ci('.')}, 'logout')]",
        ]

        for xpath in logout_xpaths:
            if is_element_present(driver, By.XPATH, xpath):
                try:
                    el = get_element(driver, xpath, locator="XPATH")
                    if el:
                        driver.execute_script("arguments[0].scrollIntoView(true);", el)
                        time.sleep(SLEEP_SHORT)
                        el.click()
                        time.sleep(SLEEP_MEDIUM)
                        log_msg("Logout Successful")
                        return True
                except Exception as e:
                    log_msg(f"Logout click failed ({xpath}): {e}")
                    continue

        log_msg("Logout button not found")
        return False

    except Exception as e:
        log_msg(f"Logout error: {e}")
        return False


def ci(xpath_part: str) -> str:
    """Wrap XPath string in lowercase translate() for case-insensitive matching.

    Args:
        xpath_part: XPath attribute or function (e.g., '@class', 'text()')

    Returns:
        XPath string with case-insensitive translation

    Example:
        ci("@class") → "translate(@class,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')"
    """
    return f"translate({xpath_part},'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')"


def tear_down(driver: Optional[webdriver.Chrome]) -> None:
    """Clean up and close the WebDriver instance.

    Args:
        driver: Selenium WebDriver instance to close
    """
    if driver is None:
        return

    try:
        driver.close()
        log_msg("Driver Closed Successfully")
    except Exception as e:
        catch(e)

    try:
        driver.quit()
        log_msg("Driver Quit Successfully")
    except Exception as e:
        catch(e)


def random_text() -> str:
    """Generate random text for PDF modification.

    Returns:
        Random string of 1-5 uppercase letters and digits
    """
    return "".join(choice(ascii_uppercase + digits) for _ in range(randint(1, 5)))


def load_naukri(headless: bool = False) -> webdriver.Chrome:
    """Initialize and launch Chrome browser to load Naukri.com.

    Args:
        headless: If True, run browser in headless mode (no visible window)

    Returns:
        Configured WebDriver instance pointed at Naukri login page

    Raises:
        RuntimeError: If Chrome driver fails to initialize
    """
    options = webdriver.ChromeOptions()
    options.add_argument("--disable-notifications")
    options.add_argument("--start-maximized")
    options.add_argument("--disable-popups")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    # Use dedicated Chrome profile to isolate cookies/sessions
    chrome_profile = Path(CHROME_PROFILE_DIR).resolve()
    chrome_profile.mkdir(parents=True, exist_ok=True)
    options.add_argument(f"--user-data-dir={chrome_profile}")

    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        log_msg("Running in headless mode")

    # Initialize Chrome driver with automatic ChromeDriver management
    driver = None
    try:
        driver = webdriver.Chrome(options=options, service=ChromeService())
    except Exception as e:
        log_msg(f"Error launching Chrome with service: {e}")
        try:
            # Fallback: try without explicit service
            driver = webdriver.Chrome(options=options)
        except Exception as fallback_error:
            raise RuntimeError(
                f"Failed to initialize Chrome driver. "
                f"Primary error: {e}. Fallback error: {fallback_error}"
            )

    log_msg("Google Chrome Launched!")
    driver.implicitly_wait(DEFAULT_IMPLICIT_WAIT)
    driver.get(NAUKRI_LOGIN_URL)
    return driver


def naukri_login(headless: bool = False) -> Tuple[bool, Optional[webdriver.Chrome]]:
    """Login to Naukri.com with provided credentials.

    Args:
        headless: If True, run browser in headless mode

    Returns:
        Tuple of (success_status, driver_instance)
    """
    status = False
    driver = None
    username_locator = "usernameField"
    password_locator = "passwordField"
    login_btn_locator = "//*[@type='submit' and normalize-space()='Login']"
    skip_locator = "//*[text() = 'SKIP AND CONTINUE']"
    close_locator = "//*[contains(@class, 'cross-icon') or @alt='cross-icon']"

    try:
        driver = load_naukri(headless)

        log_msg(f"Page title: {driver.title}")
        if "naukri.com" in driver.title.lower():
            log_msg("Website Loaded Successfully.")

        email_field = None
        password_field = None
        login_button = None

        if is_element_present(driver, By.ID, username_locator):
            email_field = get_element(driver, username_locator, locator="ID")
            time.sleep(SLEEP_SHORT)
            password_field = get_element(driver, password_locator, locator="ID")
            time.sleep(SLEEP_SHORT)
            login_button = get_element(driver, login_btn_locator, locator="XPATH")
        else:
            log_msg("Login form elements not found.")

        if email_field is not None and password_field is not None and login_button is not None:
            email_field.clear()
            email_field.send_keys(USERNAME)
            time.sleep(SLEEP_SHORT)

            password_field.clear()
            password_field.send_keys(PASSWORD)
            time.sleep(SLEEP_SHORT)

            login_button.send_keys(Keys.ENTER)
            time.sleep(SLEEP_LONG)

            # Handle popups/modals
            log_msg("Checking for popups...")
            if wait_till_element_present(driver, close_locator, "XPATH", timeout=10):
                get_element(driver, close_locator, "XPATH").click()
                time.sleep(SLEEP_SHORT)

            if wait_till_element_present(driver, skip_locator, "XPATH", timeout=5):
                get_element(driver, skip_locator, "XPATH").click()
                time.sleep(SLEEP_SHORT)

            # Verify login success
            log_msg("Waiting for login verification...")
            if wait_till_element_present(driver, "ff-inventory", locator="ID", timeout=40):
                checkpoint = get_element(driver, "ff-inventory", locator="ID")
                if checkpoint:
                    log_msg("✓ Naukri Login Successful")
                    status = True
                    return (status, driver)
                else:
                    log_msg("✗ Login checkpoint element not found")
            else:
                log_msg("✗ Login verification timeout - check credentials or Naukri UI changes")
        else:
            log_msg("✗ Could not locate login form elements")

    except Exception as e:
        catch(e)

    return (status, driver)


def update_profile(driver: webdriver.Chrome) -> None:
    """Update Naukri profile with current mobile number.

    Args:
        driver: Authenticated Selenium WebDriver instance
    """
    try:
        mobile_xpath = "//*[@name='mobile'] | //*[@id='mob_number']"
        save_xpath = "//button[@type='submit'][@value='Save Changes'] | //*[@id='saveBasicDetailsBtn']"
        view_profile_locator = "//*[contains(@class, 'view-profile')]//a"
        edit_locator = "(//*[contains(@class, 'icon edit')])[1]"
        save_confirm = "//*[text()='today' or text()='Today']"
        close_locator = "//*[contains(@class, 'crossIcon')]"

        log_msg("Navigating to profile page...")
        wait_till_element_present(driver, view_profile_locator, "XPATH", timeout=20)
        profile_element = get_element(driver, view_profile_locator, locator="XPATH")
        if not profile_element:
            log_msg("✗ Could not find view profile link")
            return
        profile_element.click()
        driver.implicitly_wait(SLEEP_SHORT)

        # Close any popups
        if wait_till_element_present(driver, close_locator, "XPATH", timeout=10):
            get_element(driver, close_locator, locator="XPATH").click()
            time.sleep(SLEEP_SHORT)

        log_msg("Looking for edit button...")
        wait_till_element_present(driver, f"{edit_locator} | {save_xpath}", "XPATH", timeout=20)

        if is_element_present(driver, By.XPATH, edit_locator):
            log_msg("Clicking edit button...")
            edit_element = get_element(driver, edit_locator, locator="XPATH")
            edit_element.click()

            wait_till_element_present(driver, mobile_xpath, "XPATH", timeout=10)
            mobile_field = get_element(driver, mobile_xpath, locator="XPATH")
            if mobile_field:
                mobile_field.clear()
                mobile_field.send_keys(MOBILE)
                driver.implicitly_wait(SLEEP_SHORT)
            else:
                log_msg("✗ Mobile number field not found")

            save_button = get_element(driver, save_xpath, locator="XPATH")
            if save_button:
                save_button.send_keys(Keys.ENTER)
                driver.implicitly_wait(SLEEP_MEDIUM)

                # Verify save
                if wait_till_element_present(driver, save_confirm, "XPATH", timeout=10):
                    if is_element_present(driver, By.XPATH, save_confirm):
                        log_msg("✓ Profile Update Successful")
                    else:
                        log_msg("✗ Profile Update Failed - confirmation not found")
            else:
                log_msg("✗ Save button not found")

        elif is_element_present(driver, By.XPATH, save_xpath):
            log_msg("Profile already in edit mode...")
            mobile_field = get_element(driver, mobile_xpath, locator="XPATH")
            if mobile_field:
                mobile_field.clear()
                mobile_field.send_keys(MOBILE)
                driver.implicitly_wait(SLEEP_SHORT)

            save_button = get_element(driver, save_xpath, locator="XPATH")
            if save_button:
                save_button.send_keys(Keys.ENTER)
                driver.implicitly_wait(SLEEP_MEDIUM)

                if wait_till_element_present(driver, "confirmMessage", locator="ID", timeout=10):
                    if is_element_present(driver, By.ID, "confirmMessage"):
                        log_msg("✓ Profile Update Successful")
                    else:
                        log_msg("✗ Profile Update Failed")
        else:
            log_msg("✗ Could not find edit or save button")

        time.sleep(SLEEP_EXTRA_LONG)

    except Exception as e:
        catch(e)



def update_resume() -> str:
    """Create a modified version of the resume PDF with hidden changes.

    Adds random text to the last page to make the file unique and bypass
    Naukri's "already uploaded" detection.

    Returns:
        Path to the modified resume file
    """
    try:
        # Generate random text with random position and font size
        random_txt = random_text()
        x_location = randint(700, 1000)  # Position text outside visible page area
        font_size = randint(1, 10)

        log_msg(f"Modifying resume with random text: '{random_txt}'")

        # Create a small PDF with random text
        packet = io.BytesIO()
        canvas_obj = canvas.Canvas(packet, pagesize=letter)
        canvas_obj.setFont("Helvetica", font_size)
        canvas_obj.drawString(x_location, 100, random_txt)
        canvas_obj.save()

        # Merge with original resume
        packet.seek(0)
        new_pdf = PdfReader(packet)

        with open(ORIGINAL_RESUME_PATH, "rb") as f:
            existing_pdf = PdfReader(f)
            page_count = len(existing_pdf.pages)
            log_msg(f"Found {page_count} pages in original PDF")

            output = PdfWriter()
            # Copy all pages except the last one
            for page_num in range(page_count - 1):
                output.add_page(existing_pdf.pages[page_num])

            # Merge modification with last page
            last_page = existing_pdf.pages[page_count - 1]
            last_page.merge_page(new_pdf.pages[0])
            output.add_page(last_page)

            # Save modified resume
            modified_path = Path(MODIFIED_RESUME_PATH).resolve()
            with open(modified_path, "wb") as output_stream:
                output.write(output_stream)

            log_msg(f"✓ Saved modified PDF: {modified_path}")
            return str(modified_path)

    except Exception as e:
        catch(e)
        log_msg(f"✗ Resume modification failed, using original: {ORIGINAL_RESUME_PATH}")

    return str(Path(ORIGINAL_RESUME_PATH).resolve())



def upload_resume(driver: webdriver.Chrome, resume_path: str) -> None:
    """Upload resume to Naukri profile.

    Args:
        driver: Authenticated Selenium WebDriver instance
        resume_path: Path to the resume PDF file to upload
    """
    try:
        attach_cv_id = "attachCV"
        lazy_attach_cv_id = "lazyAttachCV"
        upload_cv_btn = "//*[contains(@class, 'upload')]//input[@value='Update resume']"
        checkpoint_xpath = "//*[contains(@class, 'updateOn')]"
        save_xpath = "//button[@type='button']"
        close_locator = "//*[contains(@class, 'crossIcon')]"

        log_msg(f"Navigating to profile page: {NAUKRI_PROFILE_URL}")
        driver.get(NAUKRI_PROFILE_URL)

        time.sleep(SLEEP_MEDIUM)

        # Close any popups
        if wait_till_element_present(driver, close_locator, "XPATH", timeout=10):
            get_element(driver, close_locator, locator="XPATH").click()
            time.sleep(SLEEP_SHORT)

        resume_absolute_path = str(Path(resume_path).resolve())
        log_msg(f"Uploading resume from: {resume_absolute_path}")

        # Try lazy upload first
        if wait_till_element_present(driver, lazy_attach_cv_id, locator="ID", timeout=5):
            attach_element = get_element(driver, upload_cv_btn, locator="XPATH")
            if attach_element:
                attach_element.send_keys(resume_absolute_path)
                log_msg("Upload triggered via lazy attach")

        # Try standard upload
        if wait_till_element_present(driver, attach_cv_id, locator="ID", timeout=5):
            attach_element = get_element(driver, attach_cv_id, locator="ID")
            if attach_element:
                attach_element.send_keys(resume_absolute_path)
                log_msg("Upload triggered via attachCV")

        # Click save button if present
        if wait_till_element_present(driver, save_xpath, locator="ID", timeout=5):
            save_element = get_element(driver, save_xpath, locator="XPATH")
            if save_element:
                save_element.click()
                log_msg("Save button clicked")

        # Verify upload success
        log_msg("Waiting for upload confirmation...")
        wait_till_element_present(driver, checkpoint_xpath, locator="XPATH", timeout=30)
        checkpoint = get_element(driver, checkpoint_xpath, locator="XPATH")

        if checkpoint:
            last_updated_date = checkpoint.text
            today_date_1 = datetime.today().strftime("%b %d, %Y")
            today_date_2 = datetime.today().strftime("%b %#d, %Y")

            if today_date_1 in last_updated_date or today_date_2 in last_updated_date:
                log_msg(f"✓ Resume Upload Successful. Last Updated: {last_updated_date}")
            else:
                log_msg(f"✗ Resume Upload may have failed. Last Updated: {last_updated_date}")
        else:
            log_msg("✗ Resume Upload failed - confirmation element not found")

    except Exception as e:
        catch(e)

    time.sleep(SLEEP_MEDIUM)


def main() -> None:
    """Main execution flow for Naukri daily update automation."""
    log_msg("=" * 80)
    log_msg("Naukri Daily Update - Script Execution Started")
    log_msg("=" * 80)

    driver = None
    try:
        # Step 1: Login
        log_msg("Step 1: Logging in to Naukri...")
        status, driver = naukri_login(headless)

        if not status:
            log_msg("✗ Login failed. Exiting.")
            return

        # Step 2: Update profile
        log_msg("Step 2: Updating profile...")
        update_profile(driver)

        # Step 3: Upload resume
        log_msg("Step 3: Handling resume upload...")
        if Path(ORIGINAL_RESUME_PATH).exists():
            if UPDATE_PDF:
                log_msg("PDF update enabled - creating modified resume...")
                resume_path = update_resume()
                upload_resume(driver, resume_path)
            else:
                log_msg("Using original resume (PDF update disabled)")
                upload_resume(driver, ORIGINAL_RESUME_PATH)
        else:
            log_msg(f"✗ Resume not found at: {ORIGINAL_RESUME_PATH}")

        log_msg("✓ All steps completed successfully")

    except Exception as e:
        catch(e)
        log_msg("✗ Script execution failed with error")

    finally:
        # Cleanup: Logout and close browser
        if driver is not None:
            try:
                log_msg("Step 4: Logging out...")
                logout(driver)
                time.sleep(SLEEP_SHORT)
            except Exception as e:
                log_msg(f"Error during logout: {e}")
        tear_down(driver)

    log_msg("=" * 80)
    log_msg("Naukri Daily Update - Script Execution Completed")
    log_msg("=" * 80)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log_msg("\nScript interrupted by user (Ctrl+C)")
        sys.exit(0)
    except Exception as e:
        log_msg(f"Fatal error: {e}")
        catch(e)
        sys.exit(1)
