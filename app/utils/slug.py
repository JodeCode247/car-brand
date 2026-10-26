
import uuid
from slugify import slugify


def generate_slug(name: str, extend: bool = False, max_length: int = 255) -> str:
    suffix = f"-{uuid.uuid4().hex[:7]}" if extend else ""
    base = slugify(
        name,
        max_length=max_length - len(suffix),  # leave room for the hash
        word_boundary=True,                   # cut between words, not mid-word
    ) or "item"                               # fallback if the name has no letters
    return f"{base}{suffix}"