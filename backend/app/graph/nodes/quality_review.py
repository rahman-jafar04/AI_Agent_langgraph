from langchain_core.messages import SystemMessage, HumanMessage
from app.graph.state.state import WorkflowState
from pydantic import BaseModel, Field
from app.utils.llm import get_llm

class QualityReviewOutput(BaseModel):
    score: int = Field(description="Quality score from 1 to 10")
    feedback: str = Field(description="Detailed feedback for improvements if any")

def quality_reviewer_node(state: WorkflowState) -> dict:
    llm = get_llm(temperature=0.3)
    
    system_prompt = """You are an expert Content Quality Reviewer. 
    Review the generated captions for grammar, clarity, CTA strength, and policy compliance.
    Score the overall quality from 1 to 10. Output valid JSON matching the schema."""
    
    user_content = f"Captions: {state.get('captions')}"
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_content)
    ]
    
    structured_llm = llm.with_structured_output(QualityReviewOutput, method="function_calling")
    response = structured_llm.invoke(messages)
    
    return {
        "quality_score": response.score,
        "quality_feedback": response.feedback,
        "approval_status": "pending"  # Automatically set to pending approval after review
    }
