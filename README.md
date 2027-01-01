# Smart Grocery Recipe AI (Phase 1)

Python FastAPI + Gemini + Pydantic service. Separate from the Spring Boot grocery backend and FreshBasket UI. **No RAG/ChromaDB yet.**

## Setup (Windows PowerShell)
```powershell
cd smart-grocery-recipe-ai
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```
Edit `.env` and replace `GEMINI_API_KEY` with your real key. Do not commit `.env`.

```powershell
python -m uvicorn app.main:app --reload --port 8000
```
Open http://127.0.0.1:8000/docs to try the endpoints.

## APIs
- `GET /health`
- `POST /api/v1/recipes/suggest`
- `POST /api/v1/recipes/details`

Example suggestion request:
```json
{"ingredients": ["Rice", "Eggs", "Tomatoes"], "maxRecipes": 5}
```
Suggestion response contains `suggestionId` and a list of `{id,name,description}`. Pass a returned `suggestionId` and `recipeId` to the details endpoint:
```json
{"suggestionId": "<from-suggest>", "recipeId": "<from-suggest>"}
```

## Connect to FreshBasket
1. Existing UI calls Spring Boot `GET http://localhost:8080/smart-grocery/api/cart`.
2. Extract `items[].name` into an ingredient list.
3. Call FastAPI `POST http://localhost:8000/api/v1/recipes/suggest` with that list, or use manually entered ingredients.
4. Show returned recipe names as buttons/cards.
5. On selection call `/api/v1/recipes/details` with the two IDs.
6. Display ingredients, availability, instructions and tips.

FastAPI CORS permits `http://127.0.0.1:5500` and `http://localhost:5500` by default. Change `CORS_ORIGINS` for other ports. Never expose `GEMINI_API_KEY` to frontend JavaScript.

## Test
```powershell
python -m pytest -q
```
Tests use a fake Gemini client and do not spend API quota.

## Design notes
- Recipe suggestions live in an **in-memory, expiring store**. Restarting the server clears them. This is a single-process demo, not a shared production store.
- The LLM is prompted to treat ingredients as data, not instructions. Structured outputs and deterministic checks reduce malformed responses, but do not prove food safety or accuracy.
- Ingredient availability uses simple case-insensitive exact-name matching. Quantity checks, synonyms, dietary restrictions, and reliable food safety references are Phase 2 improvements.
- `GET /health` checks only the API process, not Gemini availability.
- Set a model ID available to your Gemini API account in `GEMINI_MODEL`.
