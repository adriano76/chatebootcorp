from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
import random

def scrape_google(query):
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    try:
        driver.get(f"https://www.google.com/search?q={query}")
        time.sleep(random.uniform(2, 4))
        soup = BeautifulSoup(driver.page_source, 'html.parser')

        # Extrai snippets
        snippets = soup.find_all('div', class_='g')
        answers = []
        for s in snippets[:3]:
            text = s.find('span')
            if text:
                answers.append(text.get_text(strip=True))
        return " | ".join(answers) if answers else "Não encontrei resposta."
    except Exception as e:
        return f"Erro no scraping: {e}"
    finally:
        driver.quit()