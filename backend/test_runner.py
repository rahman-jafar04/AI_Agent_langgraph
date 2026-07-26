import asyncio
from app.graph.runner import get_graph_runner

async def test():
    try:
        graph = await get_graph_runner()
        print("Success!", graph)
    except Exception as e:
        print("Error:", repr(e))

asyncio.run(test())
