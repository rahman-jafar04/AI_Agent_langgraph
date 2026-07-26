from app.graph.state.state import WorkflowState
from langchain_core.messages import SystemMessage, HumanMessage
from app.utils.llm import get_llm
import random

def analytics_node(state: WorkflowState) -> dict:
    if state.get("publishing_status") not in ["published", "published_mock"]:
        return {}
        
    llm = get_llm(temperature=0.5)
    
    # Mocking analytics data since we are mocking publishing
    mock_analytics = {
        "likes": random.randint(10, 500),
        "comments": random.randint(0, 50),
        "shares": random.randint(0, 20),
        "impressions": random.randint(500, 5000)
    }
    
    system_prompt = """You are an expert Social Media Data Analyst.
    Given the performance metrics of a recently published campaign, generate a short 2-3 sentence insight explaining what worked and providing recommendations for future posts."""
    
    user_content = f"""
    Campaign Objective: {state.get('campaign_objective')}
    Metrics: {mock_analytics}
    """
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_content)
    ]
    
    response = llm.invoke(messages)
    
    return {
        "analytics_data": {
            "metrics": mock_analytics,
            "insights": response.content
        }
    }
