from slugify import slugify
import uuid

async def generate_slug(name:str):
    base_slug = slugify(name)

    short_hash = uuid.uuid4().hex[:7]
    return f"{base_slug}-{short_hash}"
    #Example output: "toyota-camry-2026-a3f89e2"