from fastapi import HTTPException

from app.schemas.recipe import GeneratedSuggestions, RecipeDetail


def validate_suggestions(
    result: GeneratedSuggestions, limit: int
) -> GeneratedSuggestions:
    clean = []
    seen = set()
    for item in result.recipes:
        name = item.name.strip()
        if not name or len(name) > 120 or not item.description.strip():
            continue
        key = name.casefold()
        if key not in seen:
            clean.append(item.model_copy(update={"name": name}))
            seen.add(key)
        if len(clean) >= limit:
            break
    if not clean:
        raise HTTPException(502, "AI did not return usable recipe suggestions")
    return GeneratedSuggestions(recipes=clean)


def validate_detail(detail: RecipeDetail) -> RecipeDetail:
    if not detail.name.strip() or any(not s.strip() for s in detail.instructions):
        raise HTTPException(502, "AI returned incomplete recipe details")
    if any(not i.name.strip() or not i.quantity.strip() for i in detail.ingredients):
        raise HTTPException(502, "AI returned incomplete ingredient details")
    return detail
