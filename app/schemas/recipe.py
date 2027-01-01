from pydantic import BaseModel, ConfigDict, Field, field_validator


class SuggestRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ingredients: list[str] = Field(min_length=1, max_length=30)
    max_recipes: int = Field(default=5, ge=1, le=10, alias="maxRecipes")

    @field_validator("ingredients")
    @classmethod
    def check_ingredients(cls, items: list[str]) -> list[str]:
        if any(
            not isinstance(x, str) or not x.strip() or len(x.strip()) > 80
            for x in items
        ):
            raise ValueError(
                "Each ingredient must be a non-empty string of at most 80 characters"
            )
        unique = list(dict.fromkeys(x.strip() for x in items))
        return unique


class Suggestion(BaseModel):
    id: str
    name: str
    description: str


class SuggestResponse(BaseModel):
    suggestionId: str
    recipes: list[Suggestion]


class DetailRequest(BaseModel):
    suggestionId: str = Field(min_length=1, max_length=100)
    recipeId: str = Field(min_length=1, max_length=100)


class Ingredient(BaseModel):
    name: str
    quantity: str
    available: bool


class RecipeDetail(BaseModel):
    name: str
    preparationTimeMinutes: int = Field(ge=0, le=1440)
    cookingTimeMinutes: int = Field(ge=0, le=1440)
    servings: int = Field(ge=1, le=30)
    ingredients: list[Ingredient] = Field(min_length=1)
    instructions: list[str] = Field(min_length=1)
    tips: list[str] = Field(default_factory=list)


# Models for Gemini's structured output. IDs and availability are assigned by our server.
class GeneratedSuggestion(BaseModel):
    name: str
    description: str


class GeneratedSuggestions(BaseModel):
    recipes: list[GeneratedSuggestion]


class GeneratedIngredient(BaseModel):
    name: str
    quantity: str


class GeneratedDetail(BaseModel):
    name: str
    preparationTimeMinutes: int
    cookingTimeMinutes: int
    servings: int
    ingredients: list[GeneratedIngredient]
    instructions: list[str]
    tips: list[str]
