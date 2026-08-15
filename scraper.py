import time
import json
import httpx
from bs4 import BeautifulSoup
from schema import BookSchema

BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
HEADERS = {
    "User-Agent": "PoliteScraper/1.0 (Educational Bot; contact@example.com)"
}

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}

def clean_price(price_str: str) -> float:
    cleaned = "".join(c for c in price_str if c.isdigit() or c == ".")
    return float(cleaned)

def scrape_books(total_pages: int = 3):
    validated_books = []
    
    with httpx.Client(headers=HEADERS, follow_redirects=True, timeout=10.0) as client:
        for page in range(1, total_pages + 1):
            url = BASE_URL.format(page)
            print(f"Fetching page {page}: {url}")
            
            try:
                response = client.get(url)
                response.raise_for_status()
            except Exception as e:
                print(f"Failed to retrieve page {page}: {e}")
                continue

            soup = BeautifulSoup(response.text, "html.parser")
            articles = soup.select("article.product_pod")

            for article in articles:
                try:
                    # Title & URL
                    title_elem = article.h3.a
                    title = title_elem["title"]
                    book_url = title_elem["href"]

                    # Price
                    price_text = article.select_one(".price_color").text
                    price = clean_price(price_text)

                    # Stock
                    availability_text = article.select_one(".availability").text.strip()
                    in_stock = "In stock" in availability_text

                    # Rating
                    rating_class = article.select_one(".star-rating")["class"]
                    rating_str = [c for c in rating_class if c != "star-rating"][0]
                    rating = RATING_MAP.get(rating_str, 0)

                    # Validate with Pydantic
                    book = BookSchema(
                        title=title,
                        price=price,
                        rating=rating,
                        in_stock=in_stock,
                        url=book_url
                    )
                    validated_books.append(book.model_dump())

                except Exception as parse_error:
                    # Survive broken elements gracefully
                    print(f"Skipped an unparseable element: {parse_error}")
                    continue

            # Polite delay between requests
            time.sleep(1)

    return validated_books

if __name__ == "__main__":
    books = scrape_books(total_pages=3)
    print(f"\nSuccessfully collected and validated {len(books)} books.")

    with open("books.json", "w", encoding="utf-8") as f:
        json.dump(books, f, indent=2, ensure_ascii=False)
    
    print("Saved clean data to books.json")