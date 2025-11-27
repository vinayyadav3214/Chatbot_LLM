from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver
from typing import TypedDict, Annotated
from dotenv import load_dotenv

load_dotenv()
model = ChatGroq(model="llama-3.1-8b-instant")

class Chatstate(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


def chat_node(state: Chatstate) -> Chatstate:
    message = state["messages"]
    response = model.invoke(message)
    return {"messages": message + [response]}


graph = StateGraph(Chatstate)

graph.add_node("chat_node", chat_node)

graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

checkpointer = InMemorySaver()

workflow = graph.compile(checkpointer=checkpointer)

config1 = {"configurable": {"thread_id": "1"}}

initial_prompt = "tell me about india"

for message_chunk, metadata in workflow.stream(
    {"messages": [HumanMessage(content=initial_prompt)]},
    config=config1,
    stream_mode="messages"
):

    if message_chunk.content:
        print(message_chunk.content, end="", flush=True)

