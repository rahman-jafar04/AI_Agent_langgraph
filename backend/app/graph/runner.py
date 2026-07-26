import os
from langgraph.checkpoint.memory import MemorySaver
from app.graph.graph import build_graph

# Using MemorySaver for local prototyping. 
# State will be persisted in-memory while the server is running.
_memory_saver = MemorySaver()

async def get_graph_runner():
    builder = build_graph()
    
    # Compile the graph with memory checkpointer
    # Temporarily removed interrupt_before=["human_approval"] to allow auto-publishing
    graph = builder.compile(checkpointer=_memory_saver, interrupt_before=["human_approval"])
    return graph
