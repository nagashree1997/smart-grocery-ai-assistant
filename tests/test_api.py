from app.main import app
from app.schemas.recipe import (
    GeneratedDetail,
    GeneratedIngredient,
    GeneratedSuggestion,
    GeneratedSuggestions,
)
from fastapi.testclient import TestClient


class FakeClient:
    def generate(self, prompt, schema):
        if schema is GeneratedSuggestions:
            return GeneratedSuggestions(
                recipes=[GeneratedSuggestion(name="Egg Rice", description="Easy rice")]
            )
        return GeneratedDetail(
            name="Egg Rice",
            preparationTimeMinutes=5,
            cookingTimeMinutes=15,
            servings=1,
            ingredients=[GeneratedIngredient(name="Eggs", quantity="2")],
            instructions=["Cook the eggs."],
            tips=[],
        )

    def close(self):
        pass


def test_api_flow():
    old = app.state.recipe_service.client
    app.state.recipe_service.client = FakeClient()
    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/recipes/suggest", json={"ingredients": ["Eggs", "Rice"]}
            )
            assert response.status_code == 200
            body = response.json()
            response = client.post(
                "/api/v1/recipes/details",
                json={
                    "suggestionId": body["suggestionId"],
                    "recipeId": body["recipes"][0]["id"],
                },
            )
            assert response.status_code == 200
            assert response.json()["name"] == "Egg Rice"
    finally:
        app.state.recipe_service.client = old


def test_invalid_input():
    with TestClient(app) as client:
        response = client.post("/api/v1/recipes/suggest", json={"ingredients": []})
        assert response.status_code == 422
