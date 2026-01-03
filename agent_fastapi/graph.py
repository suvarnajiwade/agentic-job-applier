from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_google_genai import ChatGoogleGenerativeAI
from .tools import search_jobs, search_naukri_jobs
import os

# Define Agent State
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

# Initialize Tools
# tools = [search_jobs, search_naukri_jobs]
# Disabling Indeed (Playwright) to prevent Windows EventLoop errors
tools = [search_naukri_jobs]

# Groq Client setup handled by ChatGroq below



# Initialize Model
# Ensure GOOGLE_API_KEY is in environment variables
if not os.getenv("GOOGLE_API_KEY"):
    print("WARNING: GOOGLE_API_KEY is not set. The agent may fail.")

from langchain_groq import ChatGroq

model = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.3
)

model_with_tools = model.bind_tools(tools)


# model = ChatGoogleGenerativeAI(model="gemini-1.5-flash", api_key=os.getenv("GOOGLE_API_KEY"))
# model_with_tools = model.bind_tools(tools)

# Define Logic
def chatbot(state: AgentState):
    return {"messages": [model_with_tools.invoke(state["messages"])]}

# Build Graph
graph_builder = StateGraph(AgentState)

graph_builder.add_node("chatbot", chatbot)
tool_node = ToolNode(tools=tools)
graph_builder.add_node("tools", tool_node)

graph_builder.add_conditional_edges(
    "chatbot",
    tools_condition,
)
graph_builder.add_edge("tools", "chatbot")
graph_builder.add_edge(START, "chatbot")

# Compile with Checkpointer for Persistence
memory = MemorySaver()
graph = graph_builder.compile(checkpointer=memory)
