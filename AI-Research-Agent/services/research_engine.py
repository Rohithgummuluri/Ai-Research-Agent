from services.search_service import search_web, search_books
from services.ai_service import research_topic

def run_research(query):
    web_sources = search_web(query, limit=6)
    book_sources = search_books(query, limit=4)
    sources = web_sources + book_sources

    if not sources:
        raise RuntimeError(
            "No web or book sources were retrieved. Check SERPER_API_KEY, internet access, and API limits."
        )

    report = research_topic(query, sources)
    report["sources"] = sources
    return report
