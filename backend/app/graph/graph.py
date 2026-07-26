from langgraph.graph import StateGraph, END
from app.graph.state.state import WorkflowState
from app.graph.nodes.planner import planner_node
from app.graph.nodes.research import research_node
from app.graph.nodes.copywriter import copywriter_node
from app.graph.nodes.brand_voice import brand_voice_node
from app.graph.nodes.image_prompt import image_prompt_node
from app.graph.nodes.image_generator import image_generator_node
from app.graph.nodes.quality_review import quality_reviewer_node
from app.graph.nodes.publisher import publisher_node
from app.graph.nodes.analytics import analytics_node

def route_after_quality_review(state: WorkflowState) -> str:
    # If quality is below a threshold, send back to copywriter
    if state.get("quality_score", 10) < 7:
        return "copywriter"
    return "human_approval"

def human_approval_node(state: WorkflowState) -> dict:
    # Auto-approve for now since manual UI is not implemented
    return {"approval_status": "approved"}

def route_after_approval(state: WorkflowState) -> str:
    status = state.get("approval_status")
    if status == "rejected":
        return "copywriter"
    elif status == "approved":
        return "publisher"
    
    return "human_approval"

def build_graph():
    builder = StateGraph(WorkflowState)
    
    builder.add_node("planner", planner_node)
    builder.add_node("research", research_node)
    builder.add_node("copywriter", copywriter_node)
    builder.add_node("brand_voice", brand_voice_node)
    builder.add_node("image_prompt", image_prompt_node)
    builder.add_node("image_generator", image_generator_node)
    builder.add_node("quality_review", quality_reviewer_node)
    builder.add_node("human_approval", human_approval_node)
    builder.add_node("publisher", publisher_node)
    builder.add_node("analytics", analytics_node)
    
    builder.set_entry_point("planner")
    
    builder.add_edge("planner", "research")
    builder.add_edge("research", "copywriter")
    builder.add_edge("copywriter", "brand_voice")
    
    builder.add_edge("brand_voice", "image_prompt")
    builder.add_edge("image_prompt", "image_generator")
    builder.add_edge("image_generator", "quality_review")
    
    builder.add_conditional_edges(
        "quality_review",
        route_after_quality_review,
        {
            "copywriter": "copywriter",
            "human_approval": "human_approval"
        }
    )
    
    builder.add_conditional_edges(
        "human_approval",
        route_after_approval,
        {
            "copywriter": "copywriter",
            "publisher": "publisher",
            "human_approval": "human_approval"
        }
    )
    
    builder.add_edge("publisher", "analytics")
    builder.add_edge("analytics", END)
    
    return builder
