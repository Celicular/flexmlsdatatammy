import requests


def get_real_props(page=2):
    """Fetch real properties listing from FlexMLS.
    
    Args:
        page (int): Page number to fetch (default: 2)
    """
    url = "https://my.flexmls.com/tameladonnelly/search/idx_links/20211211180913981114000000/listings"

    params = {
        "list_view": "summary",
        "page": page,
        "_limit": 10
    }

    headers = {
        "accept": "text/html, */*; q=0.01",
        "accept-language": "en-US,en;q=0.9,hi;q=0.8,fr;q=0.7",
        "priority": "u=1, i",
        "referer": "https://my.flexmls.com/tameladonnelly/search/idx_links/20211211180913981114000000/listings",
        "sec-ch-ua": '"Not(A:Brand";v="8", "Chromium";v="144", "Google Chrome";v="144"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
        "x-csrf-token": "99c4hyOTBKLcNrxZkAFa92GuSej6quGp0+ENyKUjNZB4UEadiGQgfqXZkQJp7HCNclZnX7AXsx6xTHKEt7kMVQ==",
        "x-requested-with": "XMLHttpRequest"
    }

    cookies = {
        "SearchResultsLastViewMode": "summary",
        "selectedCartCount_idx_20020115153335025446000000": "0",
        "mapState": '{"IdxLink-20211211180913981114000000":{"zoom":12,"center":{"lat":18.333499500013765,"lng":-64.73415699999998},"bounds":"rectangle(\'18.463532 -64.677680,18.203467 -64.790634\')"}}',
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        cookies=cookies
    )

    return response.text


if __name__ == "__main__":
    response_text = get_real_props()
    print("Status Code: 200")
    print(response_text)
