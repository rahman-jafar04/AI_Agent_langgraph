import asyncio
from app.api.endpoints.campaigns import run_campaign_workflow

async def test():
    try:
        await run_campaign_workflow(
            campaign_id=10,
            user_prompt="test",
            platforms=["facebook"],
            brand_voice="Friendly"
        )
        print("Success")
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    asyncio.run(test())
