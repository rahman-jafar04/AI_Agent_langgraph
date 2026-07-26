from langchain_core.messages import SystemMessage, HumanMessage
from app.graph.state.state import WorkflowState
from pydantic import BaseModel, Field
from app.utils.llm import get_llm
from typing import List

class ImagePromptOutput(BaseModel):
    prompts: List[str] = Field(description="List of 3 highly detailed visual prompts")

def image_prompt_node(state: WorkflowState) -> dict:
    llm = get_llm(temperature=0.7)
    
    system_prompt = """You are an expert AI Image Prompt Engineer. 
    Create highly detailed visual prompts for an AI image generator based on the campaign plan.
    Include composition, colors, lighting, camera angle, branding style, mood, and realism level.
    Generate exactly 3 variations of image prompts."""
    
    user_content = f"""
    Objective: {state.get('campaign_objective')}
    Marketing Angle: {state.get('marketing_angle')}
    Brand Voice: {state.get('brand_voice')}
    """
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_content)
    ]
    
    structured_llm = llm.with_structured_output(ImagePromptOutput, method="function_calling")
    response = structured_llm.invoke(messages)
    
    return {
        "image_prompts": response.prompts
    }
