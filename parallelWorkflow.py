import operator

from langgraph.graph import StateGraph,  START, END
from services.geminiClient import llm
from typing import TypedDict,Annotated
from pydantic import BaseModel

class structuredOutpur(BaseModel):
    review:str
    score:int

model_structured=llm.with_structured_output(structuredOutpur)

essay = """
he Role of Artificial Intelligence in India

Artificial Intelligence or AI is a new thing in India. Many people are using AI now. AI is like a computer that can think little bit and do work fast. It is helping many people in different places. AI is becoming more famous every year.

AI is used in hospitals. It helps doctors to check disease and give treatment. Sometimes AI can tell what problem a patient have. In schools AI helps students for study. Many students use AI for homework and learning. It makes study easy but some students become lazy because they use AI for every answer.

AI is also used by farmers. It tells about weather and crops. This helps farmers to grow more food. Big companies also use AI. Banks use AI to stop fraud and answer customer questions. Shopping apps use AI to show things people want to buy. Some factories use AI machines because they work faster than people.

Government is also using AI. It is used in traffic and some government offices. AI can also help during flood and other problems. It saves time and makes work easy.

But AI also have some bad points. Many people think AI will take jobs from humans. Some people also worry that their data is not safe. AI is not always correct. Sometimes it gives wrong answer, so people should not trust it every time.

In the end, AI is good for India but it also have some problems. India should use AI carefully. If people use AI in a good way, it can help the country. AI is useful, but people should not depend on AI for everything.
"""

# result:structuredOutpur=model_structured.invoke(f"Please provide a review and score for the following essay: {essay}")

# print(result.score)

class reviewState(TypedDict):
    essay:str
    final_review:str
    score:Annotated[list[int] , operator.add]
    avg_score:float
    thought_analysis_feedback:str
    gramar_check_feedback:str
    deep_analysis_feedback:str
    overall_feedback:str

graph = StateGraph(reviewState)

def though_review(state: reviewState):
    essay = state["essay"]
    response:structuredOutpur = model_structured.invoke(f"Please provide a thought analysis feedback for the following essay: {essay}")
    return {"thought_analysis_feedback":response.review, "score":[response.score]}

def gramar_review(state: reviewState):
    essay = state["essay"]
    response:structuredOutpur = model_structured.invoke(f"Please provide a grammar check feedback for the following essay: {essay}")
    return {"gramar_check_feedback":response.review,"score":[response.score]}

def deep_analysis_review(state: reviewState):
    essay = state["essay"]
    response:structuredOutpur = model_structured.invoke(f"Please provide a deep analysis feedback for the following essay: {essay}")
    return {"deep_analysis_feedback":response.review, "score":[response.score]}   

def calculate_avg_score(state: reviewState):
    scores = state["score"]
    overall_feedback = f"Thought Analysis Feedback: {state['thought_analysis_feedback']}\nGrammar Check Feedback: {state['gramar_check_feedback']}\nDeep Analysis Feedback: {state['deep_analysis_feedback']}"
    response =llm.invoke(f"Please provide an overall feedback for the following essay based on the following feedbacks:\n{overall_feedback} on {essay}")
    avg_score = sum(scores) / len(scores) if scores else 0
    return {"avg_score": avg_score, "overall_feedback": response.text}

graph.add_node("though_review", though_review)
graph.add_node("gramar_review", gramar_review)  
graph.add_node("deep_analysis_review", deep_analysis_review)
graph.add_node("calculate_avg_score", calculate_avg_score)

graph.add_edge(START, "though_review")
graph.add_edge(START, "gramar_review")
graph.add_edge(START, "deep_analysis_review")

graph.add_edge("though_review", "calculate_avg_score")
graph.add_edge("gramar_review", "calculate_avg_score")
graph.add_edge("deep_analysis_review", "calculate_avg_score")

graph.add_edge("calculate_avg_score", END)

workflow=graph.compile()

result=workflow.invoke({
    "essay": essay,  
})
print(result["avg_score"], result["overall_feedback"])