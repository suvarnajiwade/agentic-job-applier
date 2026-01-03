import os
import time
import random
import json
from typing import List, Dict
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from ..db_handler import save_job_to_db

class NaukriScraper:
    def __init__(self, headless=True):
        self.headless = headless
        self.driver = None
        self.base_url = "https://www.naukri.com/"
        self.logged_in = False
        self.cookie_file = "naukri_cookies.json"

    def save_cookies(self):
        """Save cookies to a local file."""
        if self.driver:
            cookies = self.driver.get_cookies()
            with open(self.cookie_file, 'w') as f:
                json.dump(cookies, f)
            print("🍪 [Scraper] Cookies saved successfully.")

    def load_cookies(self):
        """Load cookies from local file and add to driver."""
        if not os.path.exists(self.cookie_file):
            return False
            
        try:
            with open(self.cookie_file, 'r') as f:
                cookies = json.load(f)
                
            # We need to be on the domain to add cookies
            self.driver.get(self.base_url)
            
            for cookie in cookies:
                try:
                     self.driver.add_cookie(cookie)
                except Exception as e:
                    pass # Ignore errors for individual cookies
                    
            print("🍪 [Scraper] Cookies loaded.")
            self.driver.refresh()
            time.sleep(2)
            
            # Verify login
            if "mnjuser/homepage" in self.driver.current_url or "nlogin/login" not in self.driver.current_url:
                 # Additional check: Look for profile image or logout button
                 return True
            return False
        except Exception as e:
            print(f"⚠️ [Scraper] Error loading cookies: {e}")
            return False

    def setup_driver(self):
        """Setup Selenium WebDriver with stealth configuration similar to linkedin_analyzer.py"""
        print("Setting up WebDriver for Naukri...")
        chrome_options = Options()
        
        # Basic options
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        if self.headless:
            # chrome_options.add_argument("--headless=new") # Commented out for now as Naukri can be strict, but user asked for backend tool presumably
            pass 

        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--start-maximized")
        
        # Use a local directory for user data to avoid permission issues
        import os
        current_dir = os.getcwd()
        user_data_dir = os.path.join(current_dir, "selenium_data")
        if not os.path.exists(user_data_dir):
            os.makedirs(user_data_dir)
        chrome_options.add_argument(f"--user-data-dir={user_data_dir}")
        chrome_options.add_argument("--remote-debugging-port=9222") # Helps with session attachment issues

        # Random user agent
        user_agents = [
             "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
             "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        ]
        chrome_options.add_argument(f"--user-agent={random.choice(user_agents)}")

        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Stealth scripts
        self.driver.execute_cdp_cmd('Network.setUserAgentOverride', {"userAgent": random.choice(user_agents)})
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return self.driver

    def login(self, username, password):
        """
        Log in to Naukri. Tries cookies first, then credentials.
        """
        if not self.driver: self.setup_driver()
        
        # 1. Try loading cookies
        if self.load_cookies():
             print("✅ [Scraper] Restored session from cookies.")
             self.logged_in = True
             return True
        
        # 2. Regular Login
        print(f"🔐 [Scraper] Logging in as {username}...")
        try:
            self.driver.get("https://www.naukri.com/nlogin/login")
            time.sleep(random.uniform(3, 5))
            
            # Enter username
            email_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "usernameField"))
            )
            email_field.clear()
            email_field.send_keys(username)
            
            # Enter password
            pass_field = self.driver.find_element(By.ID, "passwordField")
            pass_field.clear()
            pass_field.send_keys(password)
            
            # Click Login
            login_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Login')]")
            login_btn.click()
            
            time.sleep(random.uniform(5, 8))
            
            # Check if login successful (by url or element)
            if "mnjuser/homepage" in self.driver.current_url or "nlogin/login" not in self.driver.current_url:
                print("✅ [Scraper] Login Successful")
                self.logged_in = True
                self.save_cookies() # Save new session
                return True
            else:
                print("⚠️ [Scraper] Login might have failed. URL: " + self.driver.current_url)
                return False
                
        except Exception as e:
            print(f"❌ [Scraper] Login Error: {e}")
            return False

    def close(self):
        if self.driver:
            self.driver.quit()

    def run_search(self, keywords: str, location: str = "", experience: str = "", date_limit: str = "any") -> List[Dict]:
        """
        Search for jobs and identify Easy Apply ones.
        experience: number (e.g. "0", "1", "2")
        date_limit: '24h', '3d', '7d', or 'any'
        """
        if not self.driver:
            self.setup_driver()

        results = []
        try:
            # Construct URL (Naukri URL structure)
            # Example: https://www.naukri.com/python-jobs-in-bangalore?jobAge=1&experience=1
            
            search_url = f"{self.base_url}{keywords.replace(' ', '-')}-jobs"
            if location:
                search_url += f"-in-{location.replace(' ', '-')}"
            
            # Query Parameters
            params = []
            
            # Date Filter
            if date_limit == "24h":
                params.append("jobAge=1")
            elif date_limit == "3d":
                params.append("jobAge=3")
            elif date_limit == "7d":
                params.append("jobAge=7")
            
            # Experience Filter
            # Attempt to extract number from string (e.g. "1 year" -> "1")
            if experience:
                import re
                exp_match = re.search(r'\d+', str(experience))
                if exp_match:
                     exp_val = exp_match.group()
                     params.append(f"experience={exp_val}")
                elif "fresher" in str(experience).lower():
                     params.append("experience=0")

            if params:
                search_url += "?" + "&".join(params)
            
            print(f"🌐 [Scraper] Navigating to: {search_url}")
            self.driver.get(search_url)
            time.sleep(random.uniform(3, 6))

            # Wait for job listings
            print("⏳ [Scraper] Waiting for job listings to load...")
            wait = WebDriverWait(self.driver, 15)
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, "srp-jobtuple-wrapper")))
            
            job_tuples = self.driver.find_elements(By.CLASS_NAME, "srp-jobtuple-wrapper")
            
            print(f"👀 [Scraper] Found {len(job_tuples)} job cards on the page.")

            print(f"👀 [Scraper] Found {len(job_tuples)} job cards on the page.")

            # 1. Collect basic info first to avoid StaleElementReferenceException
            collected_jobs = []
            for index, card in enumerate(job_tuples[:5]): # Limit to 5 for auto-apply testing (speed)
                try:
                    # Scroll to element to ensure visibility
                    self.driver.execute_script("arguments[0].scrollIntoView();", card)
                    
                    title_elem = card.find_element(By.CSS_SELECTOR, "a.title")
                    title = title_elem.text
                    url = title_elem.get_attribute("href")
                    
                    # 🔍 CLIENT-SIDE FILTERING
                    # Check if title matches user keywords (case-insensitive)
                    # We split keywords by space (e.g. "AI Engineer" -> ["ai", "engineer"])
                    search_terms = keywords.lower().split()
                    title_lower = title.lower()
                    
                    # You can adjust this logic: match ANY keyword or ALL keywords.
                    # Here we use ANY match (intersection) to be safe but strict enough.
                    if not any(term in title_lower for term in search_terms):
                        print(f"      ⏭️ [Scraper] Skipping '{title}' (Mismatch with keywords: {keywords})")
                        continue

                    company_elem = card.find_element(By.CSS_SELECTOR, "a.comp-name")
                    company = company_elem.text
                    
                    # Experience extraction
                    try:
                        exp_elem = card.find_element(By.CSS_SELECTOR, "span.expwdth")
                        experience = exp_elem.text
                    except:
                        experience = "Not specified"


                    # Location extraction
                    try:
                        loc_elem = card.find_element(By.CSS_SELECTOR, "span.locWdth")
                        job_location = loc_elem.text
                    except:
                        job_location = location

                    # Salary extraction
                    try:
                        sal_elem = card.find_element(By.CSS_SELECTOR, "span.salWdth")
                        package = sal_elem.text
                    except:
                        package = "Not Disclosed"

                    # Posted Date extraction
                    try:
                        date_elem = card.find_element(By.CSS_SELECTOR, "span.job-post-day")
                        posted_date = date_elem.text
                    except:
                        try:
                           # Fallback for some cards
                           date_elem = card.find_element(By.CSS_SELECTOR, ".job-desc-footer span.fleft")
                           posted_date = date_elem.text
                        except:
                           posted_date = "Recent"

                    collected_jobs.append({
                        "title": title,
                        "company": company,
                        "url": url,
                        "location": job_location,
                        "experience": experience,
                        "package": package,
                        "posted_date": posted_date,
                        "source": "naukri"
                    })
                except Exception as e:
                    print(f"   ⚠️ [Scraper] Error collecting card {index}: {e}")
            
            # 2. Process each job (Visit and Attempt Apply)
            print(f"🔄 [Scraper] Processing {len(collected_jobs)} jobs for details and application...")
            
            for job in collected_jobs:
                updated_job = self._process_job(job)
                results.append(updated_job)
                
                # Save to DB
                save_job_to_db(updated_job)

        except Exception as e:
            print(f"❌ [Scraper] Search failed: {e}")
        finally:
            print("🛑 [Scraper] Closing driver...")
            self.close()

        print(f"✅ [Scraper] Returning {len(results)} jobs.")
        return results

    def _process_job(self, job_data):
        """
        Visits the job URL, checks for Easy Apply, and attempts to clicks it.
        """
        if not self.logged_in:
            # If not logged in, we can't apply, so just return as is
            job_data["status"] = "viewed"
            return job_data

        try:
            print(f"   👉 [Scraper] Visiting: {job_data['title']}")
            self.driver.execute_script(f"window.open('{job_data['url']}', '_blank');")
            self.driver.switch_to.window(self.driver.window_handles[-1])
            time.sleep(random.uniform(3, 5)) 

            # logic to identify and click apply
            # Naukri has different buttons: "Apply" (Simple), "Apply on Company Website"
            
            try:
                apply_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Apply')]")
                
                if apply_buttons:
                    # Check the text of the first visible apply button
                    btn = apply_buttons[0]
                    btn_text = btn.text.lower()
                    
                    if "company" in btn_text or "website" in btn_text:
                        print(f"      🏢 [Scraper] Company Website Apply: {job_data['title']}")
                        job_data["apply_method"] = "company_website"
                        job_data["status"] = "ignored" 
                        job_data["easy_apply_possible"] = False
                    else:
                        print(f"      ⚡ [Scraper] Easy Apply Available: {job_data['title']}")
                        # btn.click() # DISABLED AUTO-APPLY
                        job_data["apply_method"] = "easy_apply"
                        job_data["status"] = "pending"  # Changed from ready_to_apply
                        job_data["easy_apply_possible"] = True
                        print("      ✅ [Scraper] Marked as Easy Apply candidate.")
                else:
                    print("      ❓ [Scraper] No Apply button found")
                    job_data["status"] = "failed" # or ignored

            except Exception as e:
                print(f"      ⚠️ [Scraper] Error checking apply button: {e}")
            
            # Close tab
            self.driver.close()
            self.driver.switch_to.window(self.driver.window_handles[0])
            
        except Exception as e:
             print(f"   ❌ [Scraper] Failed to process job page: {e}")
             if len(self.driver.window_handles) > 1:
                 self.driver.close()
                 self.driver.switch_to.window(self.driver.window_handles[0])
        
        return job_data


    def _handle_application_questions(self, user_answers: dict = None):
        """
        Heuristic handler for Naukri's application modal questions (chatbot/form style).
        """
        if user_answers is None: user_answers = {}
        
        # Default fallback answers
        defaults = {
            "experience": "1",
            "notice_period": "15 Days",
            "current_ctc": "200000",
            "expected_ctc": "300000"
        }
        # Merge defaults with user answers
        answers = {**defaults, **user_answers}

        max_steps = 10 # Avoid infinite loops
        current_step = 0
            
        print("      🤖 [Apply] Checking for application questions...")
        
        while current_step < max_steps:
            try:
                time.sleep(2) # Wait for animation
                
                # Check for "Save" or "Next" or "Submit" buttons
                # Common classes/IDs for Naukri apply flow
                
                # Case 1: Text Inputs (Experience, CTC, etc.)
                text_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='number'], textarea")
                for inp in text_inputs:
                    try:
                        if not inp.is_displayed(): continue
                        
                        # Check label or placeholder
                        parent = inp.find_element(By.XPATH, "./..")
                        context = (inp.get_attribute("placeholder") or "") + (parent.text or "")
                        context = context.lower()
                        
                        # Don't overwrite if already filled
                        if inp.get_attribute("value"): continue

                        if "experience" in context or "years" in context:
                            inp.send_keys(answers.get("experience"))
                            print(f"      🖊️ [Apply] Answered Experience: {answers.get('experience')}")
                        elif "notice" in context:
                            inp.send_keys(answers.get("notice_period"))
                            print(f"      🖊️ [Apply] Answered Notice Period: {answers.get('notice_period')}")
                        elif "ctc" in context or "salary" in context:
                            inp.send_keys(answers.get("current_ctc"))
                            print("      🖊️ [Apply] Answered CTC")
                        else:
                            # 🤖 AI Fallback for unknown questions
                            ai_answer = self._generate_ai_answer(context, job_title="Job Application")
                            inp.send_keys(ai_answer)
                            print(f"      🤖 [AI-Apply] Question: '{context}' -> Answer: '{ai_answer}'")
                            
                    except Exception as e:
                         print(f"Input error: {e}")

                # Case 2: Radio/Checkboxes (Yes/No questions)
                # Heuristic: Always click the first non-selected radio/checkbox (usually "Yes" or positive)
                # Or look for "Yes" specifically
                try:
                    labels = self.driver.find_elements(By.TAG_NAME, "label")
                    for label in labels:
                        txt = label.text.lower()
                        if "yes" in txt or "immediate" in txt:
                             label.click()
                except: pass


                # Click Next/Save/Submit
                buttons = self.driver.find_elements(By.TAG_NAME, "button")
                clicked_action = False
                for btn in buttons:
                    btext = btn.text.lower()
                    if any(x in btext for x in ["save", "submit", "apply", "continue", "next"]) and btn.is_displayed() and btn.is_enabled():
                        # Avoid clicking the initial Apply button again if it's still visible (check context)
                        btn.click()
                        clicked_action = True
                        print(f"      👉 [Apply] Clicked '{btn.text}'")
                        break
                
                if not clicked_action:
                    # If no action button found, maybe we are done or stuck
                    # Check for success message
                    if "successfully applied" in self.driver.page_source.lower():
                        print("      ✅ [Apply] Application Success detected!")
                        return True
                    
                    break # Break loop if no buttons found

                current_step += 1

            except Exception as e:
                print(f"      ⚠️ [Apply] Question handling step failed: {e}")
                break
        
        return True

    def _generate_ai_answer(self, question, job_title):
        """
        Uses LangChain/Groq to generate a positive, professional answer.
        """
        try:
            from langchain_groq import ChatGroq
            # Use same key as graph.py or env
            # Hardcoded key fallback just in case, but prefer env
            model = ChatGroq(
                model="llama-3.1-8b-instant",
                api_key=os.getenv("GROQ_API_KEY"),
                temperature=0.3
            )
            
            prompt = (
                f"You are a helpful job applicant assistant. "
                f"Answer the following question for a job application ('{job_title}') in a positive, professional, and concise way (max 1 sentence). "
                f"If it asks for a number, give a reasonable one (e.g. 0 or 1). "
                f"Question: {question}"
            )
            
            response = model.invoke(prompt)
            return response.content.replace('"', '').strip()
        except:
            return "Yes" # Ultimate fallback
    def perform_applications(self, jobs: List[Dict], username, password, user_answers: dict = None):
        """
        Actually applies to the list of provided jobs.
        user_answers: dict containing user preferences like {"experience": "2", "notice_period": "15 Days"}
        """
        if not self.driver: self.setup_driver()
        
        # Login is mandatory for application
        if not self.login(username, password):
            return {"status": "error", "message": "Login failed"}

        applied_count = 0
        failed_count = 0
        
        print(f"🚀 [Scraper] Starting bulk application for {len(jobs)} jobs...")
        
        for job in jobs:
            try:
                print(f"   👉 [Apply] Processing: {job['title']}")
                self.driver.execute_script(f"window.open('{job['url']}', '_blank');")
                self.driver.switch_to.window(self.driver.window_handles[-1])
                time.sleep(random.uniform(3, 5))
                
                # Try to click Apply
                clicked = False
                try:
                    apply_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Apply')]")
                    for btn in apply_buttons:
                        if "company" not in btn.text.lower() and "website" not in btn.text.lower():
                            btn.click()
                            print(f"      ✅ [Apply] Clicked Apply for {job['title']}")
                            clicked = True
                            
                            # Handle Questionnaire / Modal
                            self._handle_application_questions(user_answers)
                            
                            time.sleep(2)
                            break
                    
                    if clicked:
                         applied_count += 1
                         job["status"] = "applied"
                         save_job_to_db(job)
                    else:
                         print(f"      ⚠️ [Apply] Could not find valid Easy Apply button for {job['title']}")
                         failed_count += 1
                         job["status"] = "failed"
                         save_job_to_db(job)
                         
                except Exception as e:
                    print(f"      ❌ [Apply] Error clicking button: {e}")
                    failed_count += 1
                    job["status"] = "failed"
                    save_job_to_db(job)

                self.driver.close()
                self.driver.switch_to.window(self.driver.window_handles[0])
                
            except Exception as e:
                print(f"   ❌ [Apply] Error handling job page: {e}")
                failed_count += 1
                
        return {"status": "success", "applied_count": applied_count, "failed_count": failed_count}

if __name__ == "__main__":
    # Test
    scraper = NaukriScraper(headless=False)
    jobs = scraper.run_search("python", "remote")
    print(jobs)
