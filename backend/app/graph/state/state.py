from typing import TypedDict, Annotated, List, Optional
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

class PlatformContent(TypedDict):
    platform: str
    caption: str
    hashtags: List[str]

class GeneratedImage(TypedDict):
    url: str
    prompt: str
    selected: bool

class WorkflowState(TypedDict):
    # Input
    user_prompt: str
    
    # Context
    campaign_objective: str
    target_audience: str
    platforms: List[str]
    marketing_angle: str
    brand_voice: str
    cta: str
    
    # Content Generation
    research_data: str
    captions: List[PlatformContent]
    image_prompts: List[str]
    generated_images: List[GeneratedImage]
    
    # Review
    quality_score: int
    quality_feedback: str
    
    # Approval
    approval_status: str # "pending", "approved", "rejected"
    user_feedback: str # In case of rejection
    
    # Publishing
    schedule_time: Optional[str]
    publishing_status: str
    
    # Conversation History
    messages: Annotated[list[BaseMessage], add_messages]
    
    # System metadata
    campaign_id: Optional[int]
    revision_count: int
