import json
import html
from bs4 import BeautifulSoup


def parse_flexmls_cards(html_content):
    soup = BeautifulSoup(html_content, "html.parser")

    listings = []

    for card in soup.select(".listingListItem"):
        listing = {}

        listing["card_id"] = card.get("id")
        listing["status"] = card.get("data-standard-status")
        listing["latitude"] = card.get("data-latitude")
        listing["longitude"] = card.get("data-longitude")
        listing["card_price"] = card.get("data-current-price")
        listing["href"] = card.get("data-href")


        embedded = card.select_one("[data-listing]")
        if embedded:
            raw = html.unescape(embedded.get("data-listing"))
            try:
                listing.update(json.loads(raw))
            except Exception:
                pass

        listing["address_line1"] = card.select_one(".line-one").text.strip() if card.select_one(".line-one") else None
        listing["address_line2"] = card.select_one(".line-two").text.strip() if card.select_one(".line-two") else None
        listing["mls_number"] = card.select_one(".mls-nbr").text.strip() if card.select_one(".mls-nbr") else None
        listing["ui_price"] = card.select_one(".price").text.strip() if card.select_one(".price") else None

        card_fields = {}
        for row in card.select(".data-row"):
            title = row.select_one(".title")
            value = row.select_one(".value")

            if title:
                key = title.text.strip().lower().replace(" ", "_")
                val = value.text.strip() if value else None
                card_fields[key] = val

        listing["card_fields"] = card_fields

        images = []

        carousel = card.select_one("[data-image-carousel-images]")
        if carousel:
            try:
                imgs = html.unescape(carousel["data-image-carousel-images"])
                images.extend(json.loads(imgs))
            except Exception:
                pass

        # also grab visible img tags
        for img in card.select("img"):
            src = img.get("src")
            if src and src not in images:
                images.append(src)

        listing["images"] = images

        listings.append(listing)

    return listings


if __name__ == "__main__":
    print("parsing props")