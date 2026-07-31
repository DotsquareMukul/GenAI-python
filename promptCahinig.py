from langgraph.graph import StateGraph, MessagesState, START, END
from services.geminiClient import llm
from typing import TypedDict

class BlogState(TypedDict):
    title:str
    outline:str
    content:str


def create_outline(state: BlogState):
    title=state["title"]
    response = llm.invoke(f"give the outline on this topic-> {title}")
    return {"outline":response.text}

def generate_content(state: BlogState):
    outline=state["outline"]
    title=state["title"]
    response = llm.invoke(f"give the content on this outline-> {outline} and on {title}make it in a blog format only in 40 words")
   
    return {"content":response.text}

graph = StateGraph(BlogState)

graph.add_node("create_outline", create_outline)
graph.add_node("generate_content",generate_content)

graph.add_edge(START, "create_outline")
graph.add_edge("create_outline", "generate_content")
graph.add_edge("generate_content", END)

graph = graph.compile()

initial_state: BlogState = {
    "title": "The Future of Artificial Intelligence",
    "outline": "",
    "content": ""
}
result = graph.invoke(initial_state)

print(result['content'])