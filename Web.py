import requests
from bs4 import BeautifulSoup
import csv

# URL
url = "https://web.archive.org/web/20260206234743/https://www.yelp.ca/biz/pai-northern-thai-kitchen-toronto-5?osq=Restaurants"


headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def scrape_popular_dishes():
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"Failed to retrieve page: {response.status_code}")
        return

    soup = BeautifulSoup(response.content, 'html.parser')
    
    
    dishes_data = []
    
    dish_items = soup.find_all('div', attrs={'data-testid': 'pdp-popular-dishes-item'})
    
    if not dish_items:
        dish_items = soup.select('div.css-1qn067n') 

    for item in dish_items:
        try:
            # Extract Dish Name
            name = item.find('p', class_='css-1p9ibgf').get_text(strip=True) if item.find('p', class_='css-1p9ibgf') else ""
            
            # Extract Price (Some dishes might not have price listed)
            price_tag = item.find('p', class_='css-1696m7p')
            price = price_tag.get_text(strip=True) if price_tag else ""
            
            # Extract Photo and Review Counts
            # These are usually grouped together in a span or p tag
            counts_text = item.find('p', class_='css-1090f5c').get_text(strip=True) if item.find('p', class_='css-1090f5c') else ""
            
            # Parsing: "458 Photos 1,173 Reviews"
            photo_count = ""
            review_count = ""
            
            if "Photos" in counts_text:
                parts = counts_text.split("Photos")
                photo_count = parts[0].strip().replace(',', '')
                if "Reviews" in parts[1]:
                    review_count = parts[1].replace('Reviews', '').strip().replace(',', '')

            dishes_data.append([name, price, photo_count, review_count])
            
        except AttributeError:
            continue

    # Output to CSV
    with open('pai_dishes.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['dish_name', 'price', 'photo_count', 'review_count'])
        writer.writerows(dishes_data)

    print("Scraping complete. Data saved to pai_dishes.csv")

if __name__ == "__main__":
    scrape_popular_dishes()