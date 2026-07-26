from langchain_core.messages import SystemMessage, HumanMessage
from app.graph.state.state import WorkflowState, PlatformContent
from pydantic import BaseModel, Field
from app.utils.llm import get_llm
from typing import List

class BrandVoiceOutput(BaseModel):
    captions: List[PlatformContent]

def brand_voice_node(state: WorkflowState) -> dict:
    llm = get_llm(temperature=0.4)
    
    brand_voice = state.get('brand_voice', 'Professional')
    
    system_prompt = f"""You are a Brand Voice Specialist. 
    Rewrite the provided social media captions to strictly match the requested brand voice: '{brand_voice}'.
    Keep the core message, emojis, and hashtags intact unless they conflict with the brand voice.
    Output valid JSON matching the schema."""
    
    user_content = f"Captions: {state.get('captions')}"
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_content)
    ]
    
    structured_llm = llm.with_structured_output(BrandVoiceOutput, method="function_calling")
    response = structured_llm.invoke(messages)
    
    captions = [{"platform": c["platform"] if isinstance(c, dict) else c.platform, 
                 "caption": c["caption"] if isinstance(c, dict) else c.caption, 
                 "hashtags": c["hashtags"] if isinstance(c, dict) else c.hashtags} 
                for c in response.captions]
    
    return {
        "captions": captions
    }
