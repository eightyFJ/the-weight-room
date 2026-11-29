"""Pagination helpers shared by the API and the reports."""


def paginate(items, page: int, per_page: int):
    """Return page `page` (1-based) of `items`, with `per_page` items per page.

    Pages past the end are empty lists. `page` and `per_page` must be >= 1 (ValueError otherwise).
    """
    if page < 1 or per_page < 1:
        raise ValueError("page and per_page must be >= 1")
    start = (page - 1) * per_page
    end = start + per_page - 1
    return list(items[start:end])


def page_count(n_items: int, per_page: int) -> int:
    if per_page < 1:
        raise ValueError("per_page must be >= 1")
    return (n_items + per_page - 1) // per_page


def iter_pages(items, per_page: int):
    """Yield successive pages until an empty page comes back."""
    page = 1
    while True:
        chunk = paginate(items, page, per_page)
        if not chunk:
            return
        yield chunk
        page += 1
