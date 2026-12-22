
import os
import requests

SERPER_URL = "https://google.serper.dev/search"
BOOKS_URL = "https://www.googleapis.com/books/v1/volumes"


def search_web(query, limit=5):
    api_key = os.getenv("SERPER_API_KEY", "").strip()

    if not api_key:
        print("SERPER_API_KEY is missing.")
        return []

    try:
        response = requests.post(
            SERPER_URL,
            headers={
                "X-API-KEY": api_key,
                "Content-Type": "application/json"
            },
            json={"q": query, "num": limit},
            timeout=25,
        )

        response.raise_for_status()
        payload = response.json()

        results = []

        for item in payload.get("organic", [])[:limit]:
            results.append({
                "title": item.get("title", "Untitled"),
                "snippet": item.get("snippet", ""),
                "url": item.get("link", ""),
                "source": "Web",
            })

        return results

    except requests.RequestException as error:
        print(f"Web search unavailable: {error}")
        return []


def search_books(query, limit=4):
    api_key = os.getenv("GOOGLE_BOOKS_API_KEY", "").strip()

    params = {
        "q": query,
        "maxResults": limit
    }

    if api_key:
        params["key"] = api_key

    try:
        response = requests.get(
            BOOKS_URL,
            params=params,
            timeout=15
        )

        if response.status_code == 429:
            print("Google Books rate limit reached. Skipping book search.")
            return []

        response.raise_for_status()
        payload = response.json()

        results = []

        for item in payload.get("items", [])[:limit]:
            info = item.get("volumeInfo", {})

            results.append({
                "title": info.get("title", "Untitled book"),
                "snippet": info.get("description", "")[:700],
                "url": info.get("infoLink", ""),
                "source": "Book",
            })

        return results

    except requests.RequestException as error:
        print(f"Google Books search unavailable: {error}")
        return []

    except (ValueError, TypeError, KeyError) as error:
        print(f"Google Books response error: {error}")
        return []
