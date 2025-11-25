"""
Selenium-based RPA automation engine
"""
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from typing import Dict, List, Optional, Any
import time
import json
import logging
from datetime import datetime
from app.config import settings
from app.security import decrypt_credentials

logger = logging.getLogger(__name__)


class RPAAutomationEngine:
    """RPA automation engine using Selenium"""
    
    def __init__(self, headless: bool = None, timeout: int = None):
        self.headless = headless if headless is not None else settings.SELENIUM_HEADLESS
        self.timeout = timeout or settings.SELENIUM_TIMEOUT
        self.driver: Optional[webdriver.Chrome] = None
        self.wait: Optional[WebDriverWait] = None
        
    def _setup_driver(self):
        """Setup Chrome WebDriver with appropriate options"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument("--headless")
        
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.set_page_load_timeout(settings.SELENIUM_PAGE_LOAD_TIMEOUT)
        self.wait = WebDriverWait(self.driver, self.timeout)
        
        logger.info("Chrome WebDriver initialized successfully")
    
    def _cleanup_driver(self):
        """Cleanup and close WebDriver"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("WebDriver closed successfully")
            except Exception as e:
                logger.error(f"Error closing WebDriver: {str(e)}")
            finally:
                self.driver = None
                self.wait = None
    
    def login_national_insurance(self, credentials: Dict[str, str]) -> bool:
        """Login to National Insurance portal"""
        try:
            if not self.driver:
                self._setup_driver()
            
            url = "https://nicportal.nic.co.in/nicportal/signin/login/broker"
            logger.info(f"Navigating to National Insurance login page: {url}")
            self.driver.get(url)
            time.sleep(3)  # Allow page to load
            
            # Decrypt credentials
            sales_channel_code = credentials.get("sales_channel_code") or credentials.get("username", "")
            if sales_channel_code:
                sales_channel_code = decrypt_credentials(sales_channel_code)
            password = decrypt_credentials(credentials.get("password", ""))
            
            # Find Sales Channel Code field
            sales_channel_selectors = [
                "input[name='salesChannelCode']",
                "input[id*='salesChannelCode']",
                "input[id*='sales']",
                "input[id*='channel']",
                "input[placeholder*='Sales Channel']",
                "input[placeholder*='Channel Code']",
                "#salesChannelCode",
                "input[type='text']"  # Fallback - first text input
            ]
            
            sales_channel_field = None
            for selector in sales_channel_selectors:
                try:
                    sales_channel_field = self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    # Verify it's the right field by checking placeholder or name
                    if "sales" in sales_channel_field.get_attribute("name") or \
                       "sales" in sales_channel_field.get_attribute("id") or \
                       "channel" in sales_channel_field.get_attribute("placeholder", "").lower():
                        break
                except TimeoutException:
                    continue
            
            if not sales_channel_field:
                # Try finding by label text
                try:
                    labels = self.driver.find_elements(By.XPATH, "//label[contains(text(), 'Sales Channel') or contains(text(), 'Channel Code')]")
                    if labels:
                        label_for = labels[0].get_attribute("for")
                        if label_for:
                            sales_channel_field = self.driver.find_element(By.ID, label_for)
                except:
                    pass
            
            if not sales_channel_field:
                raise Exception("Could not find Sales Channel Code field")
            
            sales_channel_field.clear()
            sales_channel_field.send_keys(sales_channel_code)
            logger.info("Sales Channel Code entered")
            
            # Find password field
            password_selectors = [
                "input[name='password']",
                "input[type='password']",
                "input[id*='password']",
                "#password"
            ]
            
            password_field = None
            for selector in password_selectors:
                try:
                    password_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if not password_field:
                raise Exception("Could not find password field")
            
            password_field.clear()
            password_field.send_keys(password)
            logger.info("Password entered")
            
            # Find and click login/submit button
            submit_selectors = [
                "button[type='submit']",
                "input[type='submit']",
                "button:contains('Login')",
                "button:contains('Sign in')",
                "button:contains('Submit')",
                ".login-button",
                "#login-button",
                "button.btn-primary",
                "input.btn-primary"
            ]
            
            submit_button = None
            for selector in submit_selectors:
                try:
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if submit_button.is_displayed() and submit_button.is_enabled():
                        break
                except NoSuchElementException:
                    continue
            
            if not submit_button:
                # Try pressing Enter on password field
                password_field.send_keys("\n")
                logger.info("Pressed Enter on password field")
            else:
                submit_button.click()
                logger.info("Clicked submit button")
            
            # Wait for navigation after login
            time.sleep(5)
            
            # Verify login success
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()
            
            if "login" not in current_url.lower() or "dashboard" in current_url.lower() or "home" in current_url.lower():
                logger.info("National Insurance login successful")
                return True
            elif "error" in page_source or "invalid" in page_source or "incorrect" in page_source:
                logger.warning("Login may have failed - error message detected")
                return False
            else:
                logger.info("Login appears successful (not on login page)")
                return True
                
        except Exception as e:
            logger.error(f"National Insurance login failed: {str(e)}")
            raise
    
    def login_united_insurance(self, credentials: Dict[str, str]) -> bool:
        """Login to United Insurance portal"""
        try:
            if not self.driver:
                self._setup_driver()
            
            url = "https://www.uiic.co.in/web/"
            logger.info(f"Navigating to United Insurance login page: {url}")
            self.driver.get(url)
            time.sleep(3)  # Allow page to load
            
            # Decrypt credentials
            username = decrypt_credentials(credentials.get("username", ""))
            password = decrypt_credentials(credentials.get("password", ""))
            
            # Find username field
            username_selectors = [
                "input[name='username']",
                "input[name='userid']",
                "input[id*='username']",
                "input[id*='userid']",
                "input[type='text']",
                "#username",
                "#userid"
            ]
            
            username_field = None
            for selector in username_selectors:
                try:
                    username_field = self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not username_field:
                raise Exception("Could not find username field")
            
            username_field.clear()
            username_field.send_keys(username)
            logger.info("Username entered")
            
            # Find password field
            password_selectors = [
                "input[name='password']",
                "input[type='password']",
                "input[id*='password']",
                "#password"
            ]
            
            password_field = None
            for selector in password_selectors:
                try:
                    password_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if not password_field:
                raise Exception("Could not find password field")
            
            password_field.clear()
            password_field.send_keys(password)
            logger.info("Password entered")
            
            # Find and click login/submit button
            submit_selectors = [
                "button[type='submit']",
                "input[type='submit']",
                "button:contains('Login')",
                "button:contains('Sign in')",
                ".login-button",
                "#login-button",
                "button.btn-primary"
            ]
            
            submit_button = None
            for selector in submit_selectors:
                try:
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if submit_button.is_displayed() and submit_button.is_enabled():
                        break
                except NoSuchElementException:
                    continue
            
            if not submit_button:
                password_field.send_keys("\n")
                logger.info("Pressed Enter on password field")
            else:
                submit_button.click()
                logger.info("Clicked submit button")
            
            # Wait for navigation after login
            time.sleep(5)
            
            # Verify login success
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()
            
            if "login" not in current_url.lower() or "dashboard" in current_url.lower():
                logger.info("United Insurance login successful")
                return True
            elif "error" in page_source or "invalid" in page_source:
                logger.warning("Login may have failed - error message detected")
                return False
            else:
                logger.info("Login appears successful")
                return True
                
        except Exception as e:
            logger.error(f"United Insurance login failed: {str(e)}")
            raise
    
    def login(self, url: str, credentials: Dict[str, str], insurer_name: Optional[str] = None) -> bool:
        """Perform automated login - supports generic and insurer-specific flows"""
        try:
            # Use insurer-specific login if specified
            if insurer_name:
                insurer_lower = insurer_name.lower()
                if "national" in insurer_lower:
                    return self.login_national_insurance(credentials)
                elif "united" in insurer_lower:
                    return self.login_united_insurance(credentials)
            
            # Generic login flow
            if not self.driver:
                self._setup_driver()
            
            logger.info(f"Navigating to login page: {url}")
            self.driver.get(url)
            time.sleep(2)  # Allow page to load
            
            # Decrypt credentials
            username = decrypt_credentials(credentials.get("username", ""))
            password = decrypt_credentials(credentials.get("password", ""))
            
            # Common login field selectors (adjust based on target website)
            username_selectors = [
                "input[name='username']",
                "input[name='email']",
                "input[type='email']",
                "input[id*='username']",
                "input[id*='email']",
                "#username",
                "#email"
            ]
            
            password_selectors = [
                "input[name='password']",
                "input[type='password']",
                "input[id*='password']",
                "#password"
            ]
            
            submit_selectors = [
                "button[type='submit']",
                "input[type='submit']",
                "button:contains('Login')",
                "button:contains('Sign in')",
                ".login-button",
                "#login-button"
            ]
            
            # Find and fill username
            username_field = None
            for selector in username_selectors:
                try:
                    username_field = self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not username_field:
                raise Exception("Could not find username field")
            
            username_field.clear()
            username_field.send_keys(username)
            logger.info("Username entered")
            
            # Find and fill password
            password_field = None
            for selector in password_selectors:
                try:
                    password_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if not password_field:
                raise Exception("Could not find password field")
            
            password_field.clear()
            password_field.send_keys(password)
            logger.info("Password entered")
            
            # Find and click submit button
            submit_button = None
            for selector in submit_selectors:
                try:
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if not submit_button:
                # Try pressing Enter on password field
                password_field.send_keys("\n")
            else:
                submit_button.click()
            
            # Wait for navigation after login
            time.sleep(3)
            
            # Verify login success (check if we're redirected or see dashboard)
            current_url = self.driver.current_url
            if "login" not in current_url.lower():
                logger.info("Login successful")
                return True
            else:
                logger.warning("Login may have failed - still on login page")
                return False
                
        except Exception as e:
            logger.error(f"Login failed: {str(e)}")
            raise
    
    def extract_policy_data(self, policy_params: Dict[str, Any], data_points: List[str], max_records: int = 1000) -> Dict[str, Any]:
        """Extract policy data based on insurer and policy parameters"""
        extracted_data = {
            "policies": [],
            "additional_data": {}
        }
        
        records_count = 0
        pages_crawled = 0
        
        try:
            insurer_name = policy_params.get("insurer_name", "").lower()
            policy_number = policy_params.get("policy_number")
            extraction_scope = policy_params.get("extraction_scope", "full_policy_details")
            
            if "national" in insurer_name:
                extracted_data["policies"] = self._extract_national_policy_data(
                    policy_number, extraction_scope, data_points, max_records
                )
            elif "united" in insurer_name:
                extracted_data["policies"] = self._extract_united_policy_data(
                    policy_number, extraction_scope, data_points, max_records
                )
            
            records_count = len(extracted_data["policies"])
            
            return {
                "extracted_data": extracted_data,
                "records_count": records_count,
                "pages_crawled": pages_crawled
            }
            
        except Exception as e:
            logger.error(f"Policy data extraction failed: {str(e)}")
            raise
    
    def _extract_national_policy_data(
        self, 
        policy_number: Optional[str], 
        extraction_scope: str,
        data_points: List[str],
        max_records: int
    ) -> List[Dict[str, Any]]:
        """Extract policy data from National Insurance portal"""
        policies = []
        
        try:
            # Wait for page to load after login
            time.sleep(3)
            
            # Navigate to policy search/view page
            # This will need to be customized based on actual portal structure
            # Look for policy search, policy list, or policy details page
            
            # If policy number is provided, search for specific policy
            if policy_number:
                # Find policy search field
                search_selectors = [
                    "input[name*='policy']",
                    "input[id*='policy']",
                    "input[placeholder*='policy']",
                    "#policyNumber",
                    "#policy_number"
                ]
                
                search_field = None
                for selector in search_selectors:
                    try:
                        search_field = self.wait.until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                        )
                        break
                    except TimeoutException:
                        continue
                
                if search_field:
                    search_field.clear()
                    search_field.send_keys(policy_number)
                    time.sleep(1)
                    
                    # Click search button
                    search_button_selectors = [
                        "button[type='submit']",
                        "button:contains('Search')",
                        "button:contains('Find')",
                        ".search-button",
                        "#search-button"
                    ]
                    
                    for selector in search_button_selectors:
                        try:
                            search_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                            search_btn.click()
                            break
                        except:
                            continue
                    
                    time.sleep(3)
            
            # Extract policy details
            # Look for policy information containers
            policy_selectors = [
                ".policy-details",
                ".policy-card",
                ".policy-info",
                "[data-policy-id]",
                "tr.policy-row",
                ".policy-item"
            ]
            
            policy_elements = []
            for selector in policy_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        policy_elements = elements
                        break
                except:
                    continue
            
            # If no specific policy containers found, try to extract from table or list
            if not policy_elements:
                # Try finding tables with policy data
                try:
                    tables = self.driver.find_elements(By.CSS_SELECTOR, "table")
                    for table in tables:
                        rows = table.find_elements(By.CSS_SELECTOR, "tr")
                        if len(rows) > 1:  # Has header and data rows
                            policy_elements = rows[1:]  # Skip header
                            break
                except:
                    pass
            
            for element in policy_elements[:max_records]:
                try:
                    policy_data = {}
                    
                    # Extract policy number
                    policy_num = policy_number
                    if not policy_num:
                        # Try to extract from element
                        try:
                            policy_num_elem = element.find_element(By.CSS_SELECTOR, ".policy-number, [data-policy-number]")
                            policy_num = policy_num_elem.text.strip()
                        except:
                            policy_num = f"POL-{len(policies) + 1:06d}"
                    
                    policy_data["policy_number"] = policy_num
                    policy_data["insurer_name"] = "National Insurance"
                    
                    # Extract policy status (on hold, rejected, active, etc.)
                    try:
                        status_elem = element.find_element(By.CSS_SELECTOR, ".status, .policy-status, [data-status]")
                        policy_data["status"] = status_elem.text.strip()
                    except:
                        policy_data["status"] = "unknown"
                    
                    # Extract other policy details based on extraction scope
                    if extraction_scope == "full_policy_details":
                        # Extract all available fields
                        try:
                            # Policy holder name
                            name_elem = element.find_element(By.CSS_SELECTOR, ".policy-holder, .name, [data-name]")
                            policy_data["policy_holder_name"] = name_elem.text.strip()
                        except:
                            pass
                        
                        try:
                            # Policy type
                            type_elem = element.find_element(By.CSS_SELECTOR, ".policy-type, [data-type]")
                            policy_data["policy_type"] = type_elem.text.strip()
                        except:
                            pass
                        
                        try:
                            # Premium amount
                            premium_elem = element.find_element(By.CSS_SELECTOR, ".premium, .amount, [data-premium]")
                            premium_text = premium_elem.text.strip()
                            # Clean and parse amount
                            premium_text = premium_text.replace("₹", "").replace(",", "").strip()
                            try:
                                policy_data["premium_amount"] = float(premium_text)
                            except:
                                policy_data["premium_amount"] = premium_text
                        except:
                            pass
                        
                        try:
                            # Policy dates
                            date_elem = element.find_element(By.CSS_SELECTOR, ".policy-date, .date, [data-date]")
                            policy_data["policy_date"] = date_elem.text.strip()
                        except:
                            pass
                    
                    policies.append(policy_data)
                    
                except Exception as e:
                    logger.warning(f"Error extracting policy: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"National policy extraction error: {str(e)}")
        
        return policies
    
    def _extract_united_policy_data(
        self,
        policy_number: Optional[str],
        extraction_scope: str,
        data_points: List[str],
        max_records: int
    ) -> List[Dict[str, Any]]:
        """Extract policy data from United Insurance portal"""
        policies = []
        
        try:
            # Similar structure to National, but with United-specific selectors
            time.sleep(3)
            
            # Navigate to policy search/view page
            if policy_number:
                # Search for specific policy
                search_selectors = [
                    "input[name*='policy']",
                    "input[id*='policy']",
                    "input[placeholder*='policy']",
                    "#policyNumber"
                ]
                
                search_field = None
                for selector in search_selectors:
                    try:
                        search_field = self.wait.until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                        )
                        break
                    except TimeoutException:
                        continue
                
                if search_field:
                    search_field.clear()
                    search_field.send_keys(policy_number)
                    time.sleep(1)
                    
                    # Click search
                    try:
                        search_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit'], button:contains('Search')")
                        search_btn.click()
                        time.sleep(3)
                    except:
                        pass
            
            # Extract policy details (similar to National)
            policy_selectors = [
                ".policy-details",
                ".policy-card",
                "[data-policy-id]",
                "tr.policy-row"
            ]
            
            policy_elements = []
            for selector in policy_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        policy_elements = elements
                        break
                except:
                    continue
            
            for element in policy_elements[:max_records]:
                try:
                    policy_data = {
                        "policy_number": policy_number or f"POL-{len(policies) + 1:06d}",
                        "insurer_name": "United Insurance"
                    }
                    
                    # Extract status and other details
                    try:
                        status_elem = element.find_element(By.CSS_SELECTOR, ".status, .policy-status")
                        policy_data["status"] = status_elem.text.strip()
                    except:
                        policy_data["status"] = "unknown"
                    
                    if extraction_scope == "full_policy_details":
                        # Extract full details similar to National
                        pass
                    
                    policies.append(policy_data)
                    
                except Exception as e:
                    logger.warning(f"Error extracting United policy: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"United policy extraction error: {str(e)}")
        
        return policies
    
    def extract_data(self, extraction_type: str, data_points: List[str], max_records: int = 1000) -> Dict[str, Any]:
        """Extract data based on extraction type"""
        extracted_data = {
            "user_profiles": [],
            "transactions": [],
            "additional_data": {}
        }
        
        records_count = 0
        pages_crawled = 0
        
        try:
            if extraction_type == "user_profiles":
                extracted_data["user_profiles"] = self._extract_user_profiles(data_points, max_records)
                records_count = len(extracted_data["user_profiles"])
            elif extraction_type == "financial_data":
                extracted_data["transactions"] = self._extract_transactions(data_points, max_records)
                records_count = len(extracted_data["transactions"])
            elif extraction_type == "product_catalog":
                extracted_data["additional_data"]["products"] = self._extract_products(data_points, max_records)
                records_count = len(extracted_data["additional_data"].get("products", []))
            
            return {
                "extracted_data": extracted_data,
                "records_count": records_count,
                "pages_crawled": pages_crawled
            }
            
        except Exception as e:
            logger.error(f"Data extraction failed: {str(e)}")
            raise
    
    def _extract_user_profiles(self, data_points: List[str], max_records: int) -> List[Dict[str, Any]]:
        """Extract user profile data"""
        profiles = []
        
        # This is a template - adjust selectors based on actual website structure
        try:
            # Look for user profile containers
            profile_selectors = [
                ".user-profile",
                ".profile-card",
                "[data-user-id]",
                ".user-item"
            ]
            
            profile_elements = []
            for selector in profile_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        profile_elements = elements
                        break
                except:
                    continue
            
            for element in profile_elements[:max_records]:
                try:
                    profile = {}
                    
                    # Extract user ID
                    user_id = element.get_attribute("data-user-id") or element.get_attribute("id")
                    if not user_id:
                        user_id = f"USR-{len(profiles) + 1:03d}"
                    profile["user_id"] = user_id
                    
                    # Extract personal info
                    if "user_information" in data_points:
                        profile["personal_info"] = self._extract_personal_info(element)
                    
                    # Extract account details
                    if "account_details" in data_points:
                        profile["account_details"] = self._extract_account_details(element)
                    
                    profiles.append(profile)
                    
                except Exception as e:
                    logger.warning(f"Error extracting profile: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"User profile extraction error: {str(e)}")
        
        return profiles
    
    def _extract_personal_info(self, element) -> Dict[str, Any]:
        """Extract personal information from element"""
        info = {}
        
        try:
            # Try to find name
            name_selectors = [".name", ".full-name", "[data-name]", "h1", "h2", "h3"]
            for selector in name_selectors:
                try:
                    name_elem = element.find_element(By.CSS_SELECTOR, selector)
                    info["full_name"] = name_elem.text.strip()
                    break
                except:
                    continue
            
            # Try to find email
            email_selectors = ["[href^='mailto:']", ".email", "[data-email]"]
            for selector in email_selectors:
                try:
                    email_elem = element.find_element(By.CSS_SELECTOR, selector)
                    email = email_elem.get_attribute("href") or email_elem.text
                    info["email"] = email.replace("mailto:", "").strip()
                    break
                except:
                    continue
            
            # Try to find phone
            phone_selectors = [".phone", "[data-phone]", "[href^='tel:']"]
            for selector in phone_selectors:
                try:
                    phone_elem = element.find_element(By.CSS_SELECTOR, selector)
                    phone = phone_elem.get_attribute("href") or phone_elem.text
                    info["phone"] = phone.replace("tel:", "").strip()
                    break
                except:
                    continue
            
        except Exception as e:
            logger.warning(f"Error extracting personal info: {str(e)}")
        
        return info
    
    def _extract_account_details(self, element) -> Dict[str, Any]:
        """Extract account details from element"""
        details = {}
        
        try:
            # Try to find account number
            account_selectors = [".account-number", "[data-account]", ".account-id"]
            for selector in account_selectors:
                try:
                    account_elem = element.find_element(By.CSS_SELECTOR, selector)
                    details["account_number"] = account_elem.text.strip()
                    break
                except:
                    continue
            
            # Try to find account type
            type_selectors = [".account-type", "[data-type]", ".type"]
            for selector in type_selectors:
                try:
                    type_elem = element.find_element(By.CSS_SELECTOR, selector)
                    details["account_type"] = type_elem.text.strip()
                    break
                except:
                    continue
            
            # Try to find status
            status_selectors = [".status", "[data-status]", ".account-status"]
            for selector in status_selectors:
                try:
                    status_elem = element.find_element(By.CSS_SELECTOR, selector)
                    details["status"] = status_elem.text.strip()
                    break
                except:
                    continue
            
        except Exception as e:
            logger.warning(f"Error extracting account details: {str(e)}")
        
        return details
    
    def _extract_transactions(self, data_points: List[str], max_records: int) -> List[Dict[str, Any]]:
        """Extract transaction data"""
        transactions = []
        
        try:
            # Look for transaction elements
            transaction_selectors = [
                ".transaction",
                ".transaction-item",
                "[data-transaction-id]",
                "tr.transaction-row"
            ]
            
            transaction_elements = []
            for selector in transaction_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        transaction_elements = elements
                        break
                except:
                    continue
            
            for element in transaction_elements[:max_records]:
                try:
                    transaction = {}
                    
                    # Extract transaction ID
                    txn_id = element.get_attribute("data-transaction-id") or element.get_attribute("id")
                    if not txn_id:
                        txn_id = f"TXN-{len(transactions) + 1:06d}"
                    transaction["transaction_id"] = txn_id
                    
                    # Extract user ID
                    user_id = element.get_attribute("data-user-id")
                    if user_id:
                        transaction["user_id"] = user_id
                    
                    # Extract transaction details
                    try:
                        date_elem = element.find_element(By.CSS_SELECTOR, ".date, [data-date], .transaction-date")
                        transaction["transaction_date"] = date_elem.text.strip()
                    except:
                        transaction["transaction_date"] = datetime.now().isoformat()
                    
                    try:
                        amount_elem = element.find_element(By.CSS_SELECTOR, ".amount, [data-amount], .transaction-amount")
                        amount_text = amount_elem.text.strip()
                        # Parse amount (remove currency symbols, commas)
                        amount_text = amount_text.replace("$", "").replace(",", "").strip()
                        transaction["amount"] = float(amount_text) if amount_text else None
                    except:
                        transaction["amount"] = None
                    
                    try:
                        desc_elem = element.find_element(By.CSS_SELECTOR, ".description, [data-description], .transaction-description")
                        transaction["description"] = desc_elem.text.strip()
                    except:
                        transaction["description"] = None
                    
                    transactions.append(transaction)
                    
                except Exception as e:
                    logger.warning(f"Error extracting transaction: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Transaction extraction error: {str(e)}")
        
        return transactions
    
    def _extract_products(self, data_points: List[str], max_records: int) -> List[Dict[str, Any]]:
        """Extract product catalog data"""
        products = []
        
        # Similar pattern to other extraction methods
        # This would be customized based on the actual product catalog structure
        
        return products
    
    def handle_pagination(self, max_pages: int = 100) -> int:
        """Handle pagination automatically"""
        pages_crawled = 1
        
        try:
            next_button_selectors = [
                "a.next",
                "button.next",
                "[aria-label='Next']",
                ".pagination-next",
                "a:contains('Next')",
                "button:contains('Next')"
            ]
            
            while pages_crawled < max_pages:
                next_button = None
                for selector in next_button_selectors:
                    try:
                        next_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if next_button.is_enabled():
                            break
                        else:
                            next_button = None
                    except:
                        continue
                
                if not next_button:
                    break
                
                try:
                    next_button.click()
                    time.sleep(2)  # Wait for page load
                    pages_crawled += 1
                    logger.info(f"Navigated to page {pages_crawled}")
                except Exception as e:
                    logger.warning(f"Error clicking next page: {str(e)}")
                    break
            
        except Exception as e:
            logger.error(f"Pagination error: {str(e)}")
        
        return pages_crawled
    
    def take_screenshot(self, filepath: str) -> bool:
        """Take a screenshot"""
        try:
            if self.driver:
                self.driver.save_screenshot(filepath)
                return True
        except Exception as e:
            logger.error(f"Screenshot failed: {str(e)}")
        return False
    
    def __enter__(self):
        """Context manager entry"""
        self._setup_driver()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self._cleanup_driver()

