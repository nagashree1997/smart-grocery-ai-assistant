from fastapi import APIRouter, Depends, Request

from app.schemas.recipe import (
    DetailRequest,
    RecipeDetail,
    SuggestRequest,
    SuggestResponse,
)
from app.services.recipe_service import RecipeService

router = APIRouter(prefix="/api/v1/recipes", tags=["Recipes"])


def get_recipe_service(request: Request) -> RecipeService:
    return request.app.state.recipe_service


@router.post("/suggest", response_model=SuggestResponse)
def suggest(
    payload: SuggestRequest, service: RecipeService = Depends(get_recipe_service)
):
    return service.suggest(payload)


@router.post("/details", response_model=RecipeDetail)
def details(
    payload: DetailRequest, service: RecipeService = Depends(get_recipe_service)
):
    return service.details(payload)
