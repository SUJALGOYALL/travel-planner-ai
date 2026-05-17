from typing import List, Tuple

GraphEdge = Tuple[str, str]

WORKFLOW_EDGES: List[GraphEdge] = [
    ("start", "memory_agent"),
    ("memory_agent", "intent_agent"),
    ("intent_agent", "research_agent"),
    ("research_agent", "budget_agent"),
    ("budget_agent", "itinerary_agent"),
    ("itinerary_agent", "formatter_agent"),
    ("formatter_agent", "memory_update"),
    ("memory_update", "end"),
]
