from text import slugify

def safe_filename(title):
    # NOTE: thousands of saved drafts on disk are named with this function, and the loader finds them by
    # recomputing the name. Its output must never change for any title.
    return slugify(title) + ".md"
