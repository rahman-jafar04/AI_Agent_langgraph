from langchain_core.messages import SystemMessage, HumanMessage
from app.graph.state.state import WorkflowState, PlatformContent
from pydantic import BaseModel, Field
from app.utils.llm import get_llm
from typing import List

class CopywriterOutput(BaseModel):
    captions: List[PlatformContent]

def copywriter_node(state: WorkflowState) -> dict:
    llm = get_llm(temperature=0.8)
    
    system_prompt = """You are an expert Social Media Copywriter. 
    Generate unique optimized copy for each target platform based on the campaign plan and research.
    Include emojis, hashtags, and a strong Call to Action (CTA).
    Output valid JSON matching the schema."""
    
    user_content = f"""
    Objective: {state.get('campaign_objective')}
    Target Audience: {state.get('target_audience')}
    Platforms: {', '.join(state.get('platforms', []))}
    Angle: {state.get('marketing_angle')}
    CTA: {state.get('cta')}
    Research Data: {state.get('research_data')}
    """
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_content)
    ]
    
    structured_llm = llm.with_structured_output(CopywriterOutput, method="function_calling")
    response = structured_llm.invoke(messages)
    
    captions = [{"platform": c["platform"] if isinstance(c, dict) else c.platform, 
                 "caption": c["caption"] if isinstance(c, dict) else c.caption, 
                 "hashtags": c["hashtags"] if isinstance(c, dict) else c.hashtags} 
                for c in response.captions]
    
    return {
        "captions": captions
    }
