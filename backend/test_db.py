import asyncio
from app.db.session import AsyncSessionLocal
from app.models.campaign import Campaign, CampaignStatus

async def test_db():
    async with AsyncSessionLocal() as session:
        new_campaign = Campaign(title="Test", status=CampaignStatus.GENERATING)
        session.add(new_campaign)
        await session.commit()
        await session.refresh(new_campaign)
        print(f"Successfully inserted campaign with id: {new_campaign.id}")

if __name__ == "__main__":
    asyncio.run(test_db())
