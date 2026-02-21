import requests


def get_total_mls_props():
    """Fetch total MLS properties count from FlexMLS API."""
    url = "https://my.flexmls.com/tameladonnelly/search/idx_links/20211211180913981114000000/edit"

    params = {
        "_filter": "MlsStatus Eq 'Active' And PropertyType Eq 'A','B','C','D','E','F','G','H'"
    }

    headers = {
        "accept": "*/*",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "origin": "https://my.flexmls.com",
        "referer": "https://my.flexmls.com/tameladonnelly/search/idx_links/20211211180913981114000000/listings",
        "user-agent": "Mozilla/5.0",
        "x-csrf-token": "uR8iG4zn9aqFhHhjCmkebUD49KdbVRKX2vKg9OIg9hM2mFwBJxDRdvxrVTjzhDQXUwDaEBHoQCC4X9+48LrP1g==",
        "x-requested-with": "XMLHttpRequest"
    }

    cookies = {
        "SearchResultsLastViewMode": "summary",
        "selectedCartCount_idx_20020115153335025446000000": "0",
    }

    data = {
        "_previous_mls_ids": "",
        "newOverlayShapes-checkbox": "on",
        "drawingsSelect-checkbox": "on",
        "search_fieldsMlsStatus-checkbox": "1",
        "search_fields[MlsStatus][value][]": "Active",
        "search_fieldsPropertyType-checkbox": "1",
        "search_fields[PropertyType][value][]": ["A","B","C","D","E","F","G","H"]
    }

    response = requests.post(
        url,
        params=params,
        headers=headers,
        cookies=cookies,
        data=data
    )

    if response.status_code == 200:
        response_json = response.json()
        return response_json["count"]
    
    return None


if __name__ == "__main__":
    count = get_total_mls_props()
    print(count)