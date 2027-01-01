import pytest
from app.schemas.recipe import (
    DetailRequest,
    GeneratedDetail,
    GeneratedIngredient,
    GeneratedSuggestion,
    GeneratedSuggestions,
    SuggestRequest,
)
from app.services.recipe_service import RecipeService
from fastapi import HTTPException


class FakeClient:
    def generate(self, prompt, schema):
        if schema is GeneratedSuggestions:
            return GeneratedSuggestions(
                recipes=[
                    GeneratedSuggestion(
                        name="Tomato Rice", description="Rice with tomato"
                    )
                ]
            )
        return GeneratedDetail(
            name="Tomato Rice",
            preparationTimeMinutes=10,
            cookingTimeMinutes=20,
            servings=2,
            ingredients=[
                GeneratedIngredient(name="Rice", quantity="1 cup"),
                GeneratedIngredient(name="Oil", quantity="1 tsp"),
            ],
            instructions=["Cook rice.", "Mix with tomato sauce."],
            tips=[],
        )


def test_suggest_then_details():
    service = RecipeService(FakeClient())
    suggestions = service.suggest(SuggestRequest(ingredients=["Rice", "Tomatoes"]))
    assert suggestions.recipes[0].name == "Tomato Rice"
    result = service.details(
        DetailRequest(
            suggestionId=suggestions.suggestionId, recipeId=suggestions.recipes[0].id
        )
    )
    assert result.ingredients[0].available is True
    assert result.ingredients[1].available is False
    assert len(result.instructions) == 2


def test_missing_recipe_id():
    service = RecipeService(FakeClient())
    with pytest.raises(HTTPException) as err:
        service.details(DetailRequest(suggestionId="missing", recipeId="missing"))
    assert err.value.status_code == 404


def test_bad_ingredients():
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        SuggestRequest(ingredients=[""])
