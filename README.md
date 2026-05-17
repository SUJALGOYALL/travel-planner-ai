# Travel Planner AI

A lightweight travel planning demo built with FastAPI for the backend and Streamlit for the frontend. It uses a minimal rule-based routing approach to parse user trip requests, estimate budgets, fetch weather and destination info, and return a structured trip plan.

## What this project includes

- `FastAPI` backend serving `/plan-trip`
- `Streamlit` frontend in `frontend/streamlit_app.py`
- In-memory session memory manager for conversation state
- Minimal rule-based `LLMRouter` to extract intent from plain text
- Tool classes for weather, Wikipedia summary, cost estimation, and currency conversion
- A simple workflow graph orchestrating planner agents

## Architecture Flow

This section includes both a plain Markdown flow diagram and a Mermaid diagram. If Mermaid is not rendered in your preview, the plain diagram below will still show the architecture.

```text
User request
  ↓
Streamlit frontend
  ↓
FastAPI /plan-trip
  ↓
WorkflowGraph
  ↓
memory_agent → intent_agent → research_agent → budget_agent → itinerary_agent → formatter_agent → memory_update
  ↓
Final response

research_agent → WeatherTool
research_agent → WikipediaTool
budget_agent → CostCalculator
budget_agent → CurrencyTool
```

```mermaid
flowchart TD
    U[User request] --> F[Streamlit frontend]
    F --> B[FastAPI /plan-trip]
    B --> W[WorkflowGraph]
    W --> M[memory_agent]
    M --> I[intent_agent]
    I --> R[research_agent]
    R --> BUD[budget_agent]
    BUD --> IT[itinerary_agent]
    IT --> FMT[formatter_agent]
    FMT --> MU[memory_update]
    MU --> RESP[Final response]

    R --> WT[WeatherTool]
    R --> WP[WikipediaTool]
    BUD --> CC[CostCalculator]
    BUD --> CU[CurrencyTool]
```

### Core components

- `app/main.py`
  - Starts FastAPI with CORS and registers routes
  - Initializes in-memory singletons on startup

- `app/api/routes.py`
  - Exposes the `POST /plan-trip` endpoint
  - Builds a `TravelPlannerState` and runs the workflow graph
  - Returns `PlanTripResponse` with `final_plan`, workflow `status`, and `memory_snapshot`

- `app/graph/` 
  - `workflow.py`: runs agent nodes in order
  - `nodes.py`: wraps agents as executable graph nodes
  - `edges.py`: defines the planner workflow sequence
  - `state.py`: typed state payload carried between agents

- `app/agents/`
  - `IntentAgent`: extracts destination, duration, budget, travel style, and preferences
  - `ResearchAgent`: fetches weather and destination summaries
  - `BudgetAgent`: estimates hotel, food, transport, activity, and buffer costs
  - `ItineraryAgent`: builds a simple day-by-day itinerary
  - `FormatterAgent`: assembles the final structured response
  - `MemoryAgent`: manages conversational memory persistence

- `app/services/`
  - `tool_registry.py`: exposes reusable tools
  - `llm_router.py`: lightweight parser that avoids external LLM dependencies

- `app/tools/`
  - `WeatherTool`: calls OpenWeatherMap and falls back on failure
  - `WikipediaTool`: fetches destination summaries from Wikipedia
  - `CostCalculator`: returns deterministic cost estimates
  - `CurrencyTool`: uses exchangerate.host for currency conversion

- `frontend/streamlit_app.py`
  - Provides a wide-layout Streamlit UI
  - Sends user requests to the backend
  - Displays plan overview, budget cards, itinerary, weather, insights, and session memory

## Workflow

The planner executes through the following nodes:

1. `memory_agent`
2. `intent_agent`
3. `research_agent`
4. `budget_agent`
5. `itinerary_agent`
6. `formatter_agent`
7. `memory_update`

Each node receives the shared `TravelPlannerState` and appends status metadata.

## Models

- `app/models/request_models.py`
  - `PlanTripRequest`: request payload containing `session_id` and `query`

- `app/models/response_models.py`
  - `PlanTripResponse`: response payload containing the final plan, status steps, and memory snapshot

- `app/models/tool_models.py`
  - Strongly-typed tool outputs for weather, Wikipedia, currency, and more

## Configuration

- `app/config/settings.py`
  - Supports environment variables via `pydantic-settings` or fallback parsing
  - Configurable values include:
    - `OPENWEATHER_API_KEY`
    - `DEFAULT_CURRENCY`
    - `DEFAULT_LOCALE`
    - `MAX_BUDGET_MULTIPLIER`
  - Default SQLite URL is defined but not required for the current in-memory demo

- `app/config/constants.py`
  - API endpoints and rate constants for weather, transport, food, and hotels

## Installation

```bash
cd d:/imp_projects/travel-planner-ai
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Running the backend

```bash
cd d:/imp_projects/travel-planner-ai
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Running the frontend

```bash
cd d:/imp_projects/travel-planner-ai
streamlit run frontend/streamlit_app.py
```

> The Streamlit app defaults to `http://localhost:8000` for the backend. Update `st.secrets["API_URL"]` if you need a different backend host.

## Usage

- Enter a `Session ID` and describe your travel request.
- Click `Plan Trip`.
- The UI displays:
  - destination and trip summary
  - budget breakdown
  - weather snapshot
  - day-wise itinerary
  - local insights
  - resource links
  - session memory snapshot

### Sample request

```json
{
  "session_id": "user123",
  "query": "Plan a 5-day Goa trip under ₹20,000 for two, beaches and vegetarian options."
}
```

### Sample response

```json
{
  "session_id": "user123",
  "query": "Plan a 5-day Goa trip under ₹20,000 for two, beaches and vegetarian options.",
  "final_plan": {
    "title": "5-Day Travel Plan for Goa",
    "subtitle": "Goa itinerary with approx. 2725.0 INR budget",
    "destination": "Goa",
    "duration_days": 5,
    "travel_style": "balanced",
    "preferences": {
      "vegetarian": true
    },
    "overview": "No reliable wiki summary available.",
    "weather": {
      "source": "OpenWeatherMap-fallback",
      "temperature_c": 25.0,
      "description": "Unavailable (fallback)",
      "forecast": [
        {
          "day": "today",
          "description": "Unavailable",
          "temperature": 25.0
        }
      ]
    },
    "local_insights": [
      "Goa is known for No reliable wiki summary available.",
      "Best visited in the shoulder season."
    ],
    "budget": {
      "hotel": 450,
      "food": 375,
      "transportation": 50,
      "activities": 50,
      "emergency_buffer": 93,
      "total_estimate": 1018,
      "currency": "INR"
    },
    "itinerary": {
      "days": [
        {
          "day": 1,
          "summary": "Explore Explore the city with weather around 25.0°C.",
          "activities": [
            "Visit Explore the city",
            "Local cultural walk",
            "Market exploration"
          ],
          "meals": [
            "Breakfast at a local café",
            "Lunch near the main square",
            "Dinner with sunset views"
          ],
          "transit_notes": "Typical local transit 20-40 mins depending on distance"
        }
      ],
      "recommendations": [
        "Carry a reusable water bottle",
        "Book a guided short tour for best value."
      ]
    },
    "recommendations": [
      "Carry a reusable water bottle.",
      "Book a guided short tour for the most rewarding local experience.",
      "Keep a small buffer for local purchases and transportation."
    ],
    "resource_links": [
      "https://www.openstreetmap.org",
      "https://www.lonelyplanet.com",
      "https://www.tripadvisor.com"
    ]
  },
  "status": [
    {
      "step": "intent",
      "completed": true,
      "message": "Parsed intent and preferences."
    },
    {
      "step": "research",
      "completed": true,
      "message": "Fetched destination insights and weather."
    },
    {
      "step": "budget",
      "completed": true,
      "message": "Calculated deterministic budget."
    },
    {
      "step": "itinerary",
      "completed": true,
      "message": "Generated day-wise itinerary."
    },
    {
      "step": "formatter",
      "completed": true,
      "message": "Formatted final planner response."
    }
  ],
  "memory_snapshot": {
    "conversation_history": [],
    "user_preferences": {
      "vegetarian": true
    }
  }
}
```

## Notes

- This project is intentionally lightweight and avoids heavy external LLM dependencies.
- The `LLMRouter` is rule-based and parses user text using regex patterns.
- Weather calls use OpenWeatherMap; without a valid `OPENWEATHER_API_KEY`, the planner still returns fallback weather.
- Session memory is stored in-memory and is not persisted across restarts.

## Future enhancements

- Add real LLM integration for richer natural language understanding
- Improve planner state persistence using a database
- Expand itinerary generation with actual POI and transport tools
- Add tests around the workflow graph and agent outputs

## License

This project is provided as-is for demo and prototyping purposes.
