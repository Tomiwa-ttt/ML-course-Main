import requests
from bs4 import BeautifulSoup
import re
import csv
import sys

def scrape_yelp_popular_dishes(url):
    try:
        response = requests.get(url)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching URL: {e}", file=sys.stderr)
        return

    soup = BeautifulSoup(response.content, 'html.parser')

    # Find all dish wrappers
    # Based on inspection: <div class="dishWrapper__09f24__Pb5yB ...">
    dishes = soup.find_all('div', class_=lambda c: c and 'dishWrapper' in c)

    # Prepare CSV output to stdout
    writer = csv.writer(sys.stdout)
    writer.writerow(['dish_name', 'price', 'photo_count', 'review_count'])

    rows = []
    for dish in dishes:
        # Extract Dish Name
        # <p class="... data-font-weight="bold">Name</p>
        name_tag = dish.find('p', attrs={'data-font-weight': 'bold'})
        dish_name = name_tag.get_text(strip=True) if name_tag else "Unknown"

        # Extract Price
        # <span class="price__09f24__ij400 ...">CA$23.75</span>
        # Sometimes nested in dishPhoto div
        price_tag = dish.find('span', class_=lambda c: c and 'price' in c)
        price = price_tag.get_text(strip=True) if price_tag else ""

        # Extract Photo Count
        # <span class="...">458 Photos<!-- --></span>
        # We search for a span whose text contains "Photos"
        photo_count = 0
        photo_tag = dish.find(lambda tag: tag.name == 'span' and 'Photos' in tag.get_text())
        if photo_tag:
            photo_text = photo_tag.get_text(strip=True)
            match = re.search(r'(\d+)', photo_text.replace(',', ''))
            if match:
                photo_count = int(match.group(1))
        
        # Extract Review Count
        # <span class="...">1,173 Reviews</span>
        review_count = 0
        review_tag = dish.find(lambda tag: tag.name == 'span' and 'Reviews' in tag.get_text())
        if review_tag:
            review_text = review_tag.get_text(strip=True)
            match = re.search(r'(\d+)', review_text.replace(',', ''))
            if match:
                review_count = int(match.group(1))

        rows.append([dish_name, price, photo_count, review_count])

    # Sort rows by review_count (index 3) in descending order
    rows.sort(key=lambda x: x[3], reverse=True)

    for row in rows:
        writer.writerow(row)

if __name__ == "__main__":
    url = "https://web.archive.org/web/20260206234743/https://www.yelp.ca/biz/pai-northern-thai-kitchen-toronto-5?osq=Restaurants"
    scrape_yelp_popular_dishes(url)
