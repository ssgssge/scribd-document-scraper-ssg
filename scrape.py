from selenium import webdriver
from time import sleep
from PIL import Image
from requests import get
from io import BytesIO
from itertools import count
from sys import argv
from bs4 import BeautifulSoup
from os import path, makedirs
from selenium.webdriver.common.by import By

if len(argv) == 1:
    print('No arguments, aborting...')
    exit()
elif not argv[1].startswith('https://www.scribd.com/document/'):
    print('The argument that you passed is invalid!')
    print('It must begin with "https://www.scribd.com/document/"')
    exit()
else:
    URL = argv[1]

options = webdriver.ChromeOptions()
# options.add_argument('--headless')  # Commented out to allow manual ad skipping
options.add_argument('--disable-blink-features=AutomationControlled')  # To avoid detection

driver = webdriver.Chrome(options=options)
driver.get(URL)

pages = []
# Try multiple selectors for images
img_selectors = [
    'img.absimg',
    '.absimg img',
    '.absimg',
    'img[src*="scribdassets"]',
    'img'
]
# 여기에서 페이지 범위를 설정합니다.
# 각 튜플은 포함 범위이며, 시작과 끝을 반대로 입력해도 자동으로 정리됩니다.
page_ranges = [(1, 81), (144, 117), (366, 375)]
page_numbers = []
for start, end in page_ranges:
    page_numbers.extend(range(min(start, end), max(start, end) + 1))

for i in page_numbers:
    try:
        page_element = driver.find_element(By.ID, 'outer_page_'+str(i))
    except Exception as e:
        print(f"Page {i}: {e}")
        continue

    page_url = None
    attempt = 0
    max_attempts = 60
    while page_url is None and attempt < max_attempts:
        attempt += 1
        soup = BeautifulSoup(page_element.get_attribute('innerHTML'), 'html.parser')
        for selector in img_selectors:
            elements = soup.select(selector)
            print(f"Page {i}, attempt {attempt}, selector '{selector}': found {len(elements)} elements")
            for elem in elements:
                if 'src' in elem.attrs:
                    page_url = elem['src']
                    print(f"Found src on page {i}: {page_url}")
                    break
            if page_url:
                break

        if page_url:
            break

        if attempt % 5 == 0:
            print(f"Page {i}: still no image after {attempt} attempts, scrolling and retrying...")
        driver.execute_script("scroller = window.document.querySelector('.document_scroller');scroller.scrollBy(0, 1000);")
        sleep(1)
        try:
            page_element = driver.find_element(By.ID, 'outer_page_'+str(i))
        except Exception as e:
            print(f"Page {i}: lost page element while retrying: {e}")
            break

    if page_url is None and attempt >= max_attempts:
        print(f"Page {i}: reached max attempts ({max_attempts}) without finding an image.")

    if page_url is None:
        print(f"Page {i}: Failed to find an image after retries. Aborting.")
        if i == 1:
            with open('debug_page_1.html', 'w', encoding='utf-8') as f:
                f.write(page_element.get_attribute('innerHTML'))
        exit(1)

    pages.append(page_url)
    print(page_url)
    sleep(0.3)
    driver.execute_script("scroller = window.document.querySelector('.document_scroller');scroller.scrollBy(0, 2000);")

if len(pages) == 0:
    print('Could not find any image, aborting.')
    exit()

imgs = []
for i, page in enumerate(pages):
    response = get(page)
    img = Image.open(BytesIO(response.content))
    imgs.append(img)

filename = URL.split('/')[-1] + '.pdf'
if not path.exists('Download'):
    makedirs('Download')
imgs[0].save(path.join('Download', filename), save_all=True, append_images=imgs[1:])