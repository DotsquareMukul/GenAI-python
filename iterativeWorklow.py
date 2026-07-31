# iteraive worklfow for genrating the tweets from the given topic

import operator

from langgraph.graph import StateGraph,  START, END
from services.geminiClient import llm
from typing import TypedDict,Annotated,Literal
from pydantic import BaseModel

class structuredOutpur(BaseModel):
    evaluation:Literal["approved","needs_improvement"]
    feedBack:str

structred_llm=llm.with_structured_output(structuredOutpur)    

class tweetState(TypedDict):
    topic:str
    tweet:str
    tweets:Annotated[list[str], operator.add]
    evauation :Literal["approved","needs_improvement"]
    iteration:int
    max_iterations:int

def generate_tweet(state: tweetState):
    topic = state["topic"]
    response = llm.invoke(f"Generate a tweet on the topic: {topic} only of 10 lines of paragraph ")
    print(f"the given tweet is :{response.text}")
    return {"tweet":response.text}    

def evalute_tweet(state: tweetState):
    tweet = state["tweet"]
    response:structuredOutpur = structred_llm.invoke(f"Evaluate the following tweet: {tweet}. Is it approved or needs_improvement ? give response as approved or needs_improvement only resp")
    print(f"The evaluate response is: {response.evaluation}")
    return {"evauation":response.evaluation}

def optimize_tweet(state:tweetState):
    tweet=state["tweet"]
    response=llm.invoke(f"optimze this  tweet {tweet} and give better version of it and dont use line more than 10 line paragraph")
    return {"tweet":response.text,"iteration":state["iteration"]+1,"tweets":[response.text]}


def route_tweet(state: tweetState):
    if (
        state["evauation"] == "approved"
        or state["iteration"] >= state["max_iterations"]
        ):
            return "approved"
    else:
            return "needs_improvement"
graph = StateGraph(tweetState)
graph.add_node("generate_tweet", generate_tweet)
graph.add_node( "evalute_tweet", evalute_tweet)
graph.add_node("optimize_tweet",optimize_tweet)
graph.add_edge(START,"generate_tweet")
graph.add_edge("generate_tweet","evalute_tweet")
graph.add_conditional_edges("evalute_tweet",route_tweet,{"approved":END,"needs_improvement":"optimize_tweet"})
graph.add_edge("optimize_tweet","evalute_tweet")

workflow=graph.compile()
intial_state:tweetState={
     "topic":"Indian Railway",
     "max_iterations":5,
     "iteration":1
      
}
result:tweetState=workflow.invoke(intial_state)
print(result["iteration"],result["evauation"] )