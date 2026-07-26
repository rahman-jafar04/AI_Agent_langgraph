from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.graph.runner import get_graph_runner
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.models.campaign import Campaign, CampaignStatus

router = APIRouter()

class ApprovalInput(BaseModel):
    approved: bool
    feedback: str = ""

@router.get("/{campaign_id}/state")
async def get_workflow_state(campaign_id: int):
    graph = await get_graph_runner()
    config = {"configurable": {"thread_id": str(campaign_id)}}
    state = await graph.aget_state(config)
    
    if not state or not state.values:
        raise HTTPException(status_code=404, detail="Workflow state not found")
        
    return {
        "status": "pending_approval" if len(state.next) > 0 and state.next[0] == "human_approval" else "processing",
        "state": state.values,
        "next": state.next
    }

@router.post("/{campaign_id}/approve")
async def approve_workflow(campaign_id: int, approval: ApprovalInput, db: AsyncSession = Depends(get_db)):
    graph = await get_graph_runner()
    config = {"configurable": {"thread_id": str(campaign_id)}}
    
    state = await graph.aget_state(config)
    if not state or len(state.next) == 0 or state.next[0] != "human_approval":
        raise HTTPException(status_code=400, detail="Workflow is not waiting for approval")
    
    status_str = "approved" if approval.approved else "rejected"
    
    await graph.aupdate_state(config, {"approval_status": status_str, "user_feedback": approval.feedback}, as_node="human_approval")
    
    import asyncio
    asyncio.create_task(resume_graph(graph, config, campaign_id))
    
    campaign = await db.get(Campaign, campaign_id)
    if campaign:
        campaign.status = CampaignStatus.APPROVED if approval.approved else CampaignStatus.REJECTED
        await db.commit()
    
    return {"message": "Workflow resumed", "status": status_str}

async def resume_graph(graph, config, campaign_id: int):
    try:
        final_state = None
        async for output in graph.astream(None, config=config):
            pass
            
        state_snapshot = await graph.aget_state(config)
        is_pending_approval = state_snapshot and len(state_snapshot.next) > 0 and state_snapshot.next[0] == "human_approval"
        
        if state_snapshot:
            final_state = state_snapshot.values
            
        if final_state:
            from app.db.session import AsyncSessionLocal
            from app.models.campaign import Campaign, CampaignStatus
            from app.models.post import Post, PostStatus
            from app.models.image import Image
            from sqlalchemy import select
            
            async with AsyncSessionLocal() as session:
                # 1. Update Campaign status
                pub_status = final_state.get("publishing_status", "failed")
                
                campaign = await session.get(Campaign, campaign_id)
                if campaign:
                    if is_pending_approval:
                        campaign.status = CampaignStatus.PENDING_APPROVAL
                    else:
                        campaign.status = CampaignStatus.PUBLISHED if pub_status in ["published", "published_mock"] else CampaignStatus.FAILED
                
                # 2. Update existing Posts' status (if publishing completed)
                if not is_pending_approval:
                    post_status = PostStatus.PUBLISHED if pub_status in ["published", "published_mock"] else PostStatus.FAILED
                    query = select(Post).where(Post.campaign_id == campaign_id)
                    result = await session.execute(query)
                    posts = result.scalars().all()
                    for p in posts:
                        p.status = post_status
                
                # 3. Update revised images and posts if loopback (rejection) occurred
                if is_pending_approval:
                    from sqlalchemy import delete
                    await session.execute(delete(Post).where(Post.campaign_id == campaign_id))
                    await session.execute(delete(Image).where(Image.campaign_id == campaign_id))
                    await session.flush()
                    
                    # Insert new images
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
                        await session.flush()
                        if img_data.get("selected", False) and not saved_image_id:
                            saved_image_id = new_image.id
                            
                    # Insert new posts
                    captions = final_state.get("captions", [])
                    from app.models.post import Platform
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
                            status=PostStatus.DRAFT
                        )
                        session.add(new_post)
                        
                await session.commit()
                print(f"Resumed workflow save complete for campaign {campaign_id}")
    except Exception as e:
        print(f"Error resuming graph: {e}")
