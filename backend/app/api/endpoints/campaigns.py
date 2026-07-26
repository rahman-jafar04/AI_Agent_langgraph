from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import List, Optional

from app.db.session import get_db
from app.models.campaign import Campaign, CampaignStatus
from app.graph.runner import get_graph_runner
from langchain_core.messages import HumanMessage
import asyncio

router = APIRouter()

class CampaignCreate(BaseModel):
    title: str
    user_prompt: str
    platforms: List[str] = ["facebook", "instagram"]
    brand_voice: str = "Professional"

from sqlalchemy import select
from sqlalchemy.orm import selectinload

@router.get("/")
async def get_campaigns(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    query = select(Campaign).order_by(Campaign.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    campaigns = result.scalars().all()
    
    return [
        {
            "id": c.id,
            "title": c.title,
            "status": c.status.value,
            "created_at": c.created_at
        } for c in campaigns
    ]

@router.get("/{campaign_id}")
async def get_campaign(
    campaign_id: int,
    db: AsyncSession = Depends(get_db)
):
    # Eager load the related posts and images
    query = select(Campaign).options(
        selectinload(Campaign.posts),
        selectinload(Campaign.images)
    ).where(Campaign.id == campaign_id)
    
    result = await db.execute(query)
    campaign = result.scalar_one_or_none()
    
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
        
    return {
        "id": campaign.id,
        "title": campaign.title,
        "status": campaign.status.value,
        "created_at": campaign.created_at,
        "images": [
            {
                "id": img.id,
                "url": img.image_url,
                "prompt": img.prompt,
                "is_selected": img.is_selected
            } for img in campaign.images
        ],
        "posts": [
            {
                "id": post.id,
                "platform": post.platform.value,
                "content": post.content,
                "status": post.status.value
            } for post in campaign.posts
        ]
    }

@router.post("/", response_model=dict)
async def create_campaign(
    campaign_in: CampaignCreate, 
    db: AsyncSession = Depends(get_db)
):
    print("Received campaign request")
    new_campaign = Campaign(
        title=campaign_in.title,
        status=CampaignStatus.GENERATING
    )
    db.add(new_campaign)
    print("Committing to db...")
    await db.commit()
    print("Refreshing db...")
    await db.refresh(new_campaign)
    print("Creating background task...")
    
    asyncio.create_task(
        run_campaign_workflow(
            campaign_id=new_campaign.id,
            user_prompt=campaign_in.user_prompt,
            platforms=campaign_in.platforms,
            brand_voice=campaign_in.brand_voice
        )
    )
    
    print("Returning response...")
    return {"id": new_campaign.id, "status": new_campaign.status.value, "message": "Campaign workflow started."}

async def run_campaign_workflow(campaign_id: int, user_prompt: str, platforms: List[str], brand_voice: str):
    graph = await get_graph_runner()
    
    config = {"configurable": {"thread_id": str(campaign_id)}}
    
    state_input = {
        "user_prompt": user_prompt,
        "platforms": platforms,
        "brand_voice": brand_voice,
        "campaign_id": campaign_id,
        "revision_count": 0,
        "messages": [HumanMessage(content=user_prompt)]
    }
    
    try:
        final_state = None
        async for output in graph.astream(state_input, config=config):
            pass
            
        # Get final state from checkpointer
        state_snapshot = await graph.aget_state(config)
        is_pending_approval = state_snapshot and len(state_snapshot.next) > 0 and state_snapshot.next[0] == "human_approval"
        if state_snapshot:
            final_state = state_snapshot.values
            
        if final_state:
            # Import models here to avoid circular imports
            from app.db.session import AsyncSessionLocal
            from app.models.campaign import CampaignStatus
            from app.models.post import Post, PostStatus, Platform
            from app.models.image import Image
            
            print("Saving workflow output to database...")
            async with AsyncSessionLocal() as session:
                # 1. Save generated images
                generated_images = final_state.get("generated_images", [])
                saved_image_id = None
                
                for img_data in generated_images:
                    new_image = Image(
                        campaign_id=campaign_id,
                        prompt=img_data.get("prompt", ""),
                        image_url=img_data.get("url", ""),
                        is_selected=img_data.get("selected", False)
                    )
                    session.add(new_image)
                    await session.flush()  # To get the ID
                    if img_data.get("selected", False) and not saved_image_id:
                        saved_image_id = new_image.id
                        
                # 2. Save captions (Posts)
                captions = final_state.get("captions", [])
                pub_status = final_state.get("publishing_status", "failed")
                if is_pending_approval:
                    post_status = PostStatus.DRAFT
                else:
                    post_status = PostStatus.PUBLISHED if pub_status in ["published", "published_mock"] else PostStatus.FAILED
                
                for cap_data in captions:
                    platform_str = cap_data.get("platform", "").lower()
                    if "twitter" in platform_str or "x" in platform_str:
                        platform_str = "x"
                    elif "facebook" in platform_str or platform_str == "fb":
                        platform_str = "facebook"
                    elif "instagram" in platform_str or platform_str == "ig":
                        platform_str = "instagram"
                    elif "linkedin" in platform_str:
                        platform_str = "linkedin"
                        
                    try:
                        platform_enum = Platform(platform_str)
                    except ValueError:
                        continue
                        
                    new_post = Post(
                        campaign_id=campaign_id,
                        platform=platform_enum,
                        content=cap_data.get("caption", ""),
                        image_id=saved_image_id,
                        status=post_status
                    )
                    session.add(new_post)
                    
                # 3. Update Campaign status
                campaign = await session.get(Campaign, campaign_id)
                if campaign:
                    if is_pending_approval:
                        campaign.status = CampaignStatus.PENDING_APPROVAL
                    else:
                        campaign.status = CampaignStatus.PUBLISHED if pub_status in ["published", "published_mock"] else CampaignStatus.FAILED
                
                await session.commit()
                print("Database save complete!")
            
    except Exception as e:
        print(f"Workflow error: {e}")
        # Mark campaign as failed
        from app.db.session import AsyncSessionLocal
        from app.models.campaign import CampaignStatus
        async with AsyncSessionLocal() as session:
            campaign = await session.get(Campaign, campaign_id)
            if campaign:
                campaign.status = CampaignStatus.FAILED
                await session.commit()
