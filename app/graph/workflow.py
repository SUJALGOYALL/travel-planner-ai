from typing import Dict, List
from app.graph.state import TravelPlannerState
from app.graph.nodes import AgentNode
from app.graph.edges import WORKFLOW_EDGES
from app.utils.logger import logger


class WorkflowGraph:
    def __init__(self, nodes: Dict[str, AgentNode]):
        self.nodes = nodes
        self.edges = WORKFLOW_EDGES
        logger.info("WorkflowGraph initialized with nodes: %s", list(nodes.keys()))

    async def run(self, initial_state: TravelPlannerState) -> TravelPlannerState:
        state = initial_state
        node_map = {source: target for source, target in self.edges}
        current = "start"
        while current != "end":
            next_node = node_map.get(current)
            if not next_node:
                break
            logger.debug("Transitioning from %s to %s", current, next_node)
            if next_node == "end":
                # reached terminal node
                break
            agent = self.nodes.get(next_node)
            if not agent:
                raise RuntimeError(f"Missing workflow node: {next_node}")
            state = await agent.execute(state)
            current = next_node
        return state
