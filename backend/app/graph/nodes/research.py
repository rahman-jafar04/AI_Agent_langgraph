from langchain_core.messages import SystemMessage, HumanMessage
from app.graph.state.state import WorkflowState
from app.utils.llm import get_llm

def research_node(state: WorkflowState) -> dict:
    llm = get_llm(temperature=0.5)
    
    system_prompt = """You are an expert Social Media Researcher. 
    Analyze the provided campaign objective, target audience, and marketing angle. 
    Output a concise summary of industry trends, relevant keywords, and platform best practices for the chosen platforms."""
    
    user_content = f"""
    Objective: {state.get('campaign_objective')}
    Target Audience: {state.get('target_audience')}
    Platforms: {', '.join(state.get('platforms', []))}
    Angle: {state.get('marketing_angle')}
    """
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_content)
    ]
    
    response = llm.invoke(messages)
    
    return {
        "research_data": response.content
    }
