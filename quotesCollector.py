import json
import hashlib
import time
import random

import undetected_chromedriver as uc

from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from bs4 import BeautifulSoup

# think about using playwright or puppeteer
class QuoteCollector:
    def __init__(self):
        self.results = {}

    def get_results(self) -> dict:
        self.walk_by_source()
        return self.results

    def walk_by_source(self) -> None:
        driver = self.get_driver()
        if not driver:
            print("Driver not initialized.")
            return
        
        current_page = 1
        limit = 3

        driver.get('https://quotes.toscrape.com/js/')

        while current_page <= limit:
            random_sleep = random.randint(3, 10)
            time.sleep(random_sleep)

            try:
                element = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CLASS_NAME, "quote"))
                )
            except TimeoutException:
                print('Button "next" not found on page:', current_page)
                driver.quit()
                return

            html_content = driver.page_source
            if not self.source_processing(html_content):
                print("Source processing failed on page:", current_page)
                break

            current_page += 1

            try:
                element = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CLASS_NAME, "next"))
                )
                next_button = driver.find_element(By.CSS_SELECTOR, '.next > a')
                next_button.click()
            except TimeoutException:
                print('Button "next" not found on page:', current_page)
                driver.quit()
                return

    def get_driver(self) -> uc.Chrome:
        driver = uc.Chrome(headless=True, version_main=136,
                           use_subprocess=False)
        return driver

    def source_processing(self, content: str) -> bool:
        count_before = len(self.results)

        doc = BeautifulSoup(content, 'html.parser')
        quotes = doc.find_all('div', class_='quote')
        if not quotes:
            print("No quotes found in the content.")
            return False
        
        for quote in quotes:
            text = quote.find('span', class_='text').get_text(strip=True)
            text = text.replace('\u201c', '').replace('\u201d', '')

            if not text:
                print("Empty quote text found.")
                continue

            key = hashlib.md5(text.encode('utf-8')).hexdigest()

            author = quote.find('small', class_='author').get_text(strip=True)
            
            tags_element = quote.css.select('.tags > a')
            tags = [tag.get_text(strip=True) for tag in tags_element]

            if key not in self.results:
                self.results[key] = {
                    'text': text,
                    'author': author,
                    'tags': tags
                }
            else:
                print(f"Duplicate quote found: {text}")

        count_after = len(self.results)
        if count_after == count_before:
            print("No new quotes found. Probably pagination didn't work.")
            return False

        return True


if __name__ == "__main__":
    Collector = QuoteCollector()
    results = Collector.get_results()
    if results:
        print(json.dumps(results, indent=4))
    else:
        print("No results found.")
