from langchain_core.messages import SystemMessage, HumanMessage
from app.graph.state.state import WorkflowState
from pydantic import BaseModel, Field
from app.utils.llm import get_llm

class PlannerOutput(BaseModel):
    objective: str = Field(description="The main goal of the campaign")
    target_audience: str = Field(description="The target audience for the campaign")
    platforms: list[str] = Field(description="The target platforms (e.g., facebook, instagram)")
    marketing_angle: str = Field(description="The angle or hook for the marketing campaign")
    cta: str = Field(description="The Call to Action")

def planner_node(state: WorkflowState) -> dict:
    llm = get_llm(temperature=0.7)
    
    system_prompt = """You are an expert Social Media Marketing Planner. 
    Analyze the user's prompt and extract/plan the campaign objective, target audience, target platforms, marketing angle, and Call to Action (CTA).
    Output valid JSON matching the schema."""
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"User Prompt: {state.get('user_prompt')}")
    ]
    
    structured_llm = llm.with_structured_output(PlannerOutput, method="function_calling")
    response = structured_llm.invoke(messages)
    
    existing_platforms = state.get("platforms")
    platforms = existing_platforms if existing_platforms else response.platforms
    
    return {
        "campaign_objective": response.objective,
        "target_audience": response.target_audience,
        "platforms": platforms,
        "marketing_angle": response.marketing_angle,
        "cta": response.cta
    }
