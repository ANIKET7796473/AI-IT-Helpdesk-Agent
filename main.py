from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph import MessagesState
from pydantic import BaseModel,Field
from typing import Literal
from langchain_ollama import ChatOllama
from typing import Annotated
import operator
from langchain_core.messages import HumanMessage, AIMessage
llm = ChatOllama(
    model="qwen3:4b",
    temperature=0.2,
    num_ctx=4096,
    num_predict=300,
    reasoning=False
)
class ComplaintClassification(BaseModel):
    category:Literal[
        "network",
        "system",
        "software",
        "general"
    ]
    confidence:float=Field(
        ge=0,
        le=1
    )
    reason:str

structured_llm=llm.with_structured_output(
    ComplaintClassification,
    method="json_schema"
)
# 2. Define agent state
class AgentState(MessagesState):
    complaint: str
    category: str
    response: str
    confidence:float
    reason:str
    logs:Annotated[list[str],operator.add]


# 3. Classification node

def classify_issue(state: AgentState):

    prompt = f"""
    Classify the following IT complaint.

    Categories:
    network
    system
    software
    general

    Complaint: {state['complaint']}

    Rules:
    - Internet, Wi-Fi, router = network
    - Laptop, computer, slow system = system
    - Python, application, software error = software
    - Other problems = general

    Return exactly one category name.
    """

    result = structured_llm.invoke(prompt)
    print("category",result.category)
    print("confidence",result.confidence)
    print("reason",result.reason)
    return{
        "category": result.category,
        "confidence": result.confidence,
        "reason":   result.reason
    }
# 4. Router function
def router(state: AgentState):
    if state["confidence"]< 0.7:
        return "review"

    return state["category"]


# 5. Common solution generator


def generate_solution(state: AgentState, department: str):

    prompt = f"""
    /no_think

    You are an IT Helpdesk Assistant.

    Employee problem: {state['complaint']}
    Department: {department}

    Give ONLY the final answer in this format:

    Possible reason:
    Write one short sentence.

    Troubleshooting steps:
    1. First step.
    2. Second step.
    3. Third step.

    Contact IT support:
    Write one short sentence.

    Rules:
    - Use simple English.
    - No introduction.
    - No internal reasoning.
    - Maximum 120 words.
    """

    result = llm.invoke(prompt)

    response = result.content.strip()

    if not response:
        response = "Unable to generate a solution. Contact IT support."

    return {"response": response}
def chatbot(state:AgentState):
    response=llm.invoke(state["messages"])
    return{
        "messages":[response]
    }

# 6. Department nodes
def network_node(state: AgentState):
    result=generate_solution(state, "Network Support")
    return {
        "response": result["response"],
        "logs": ["Network department checked"]
    }



def system_node(state: AgentState):
    result=generate_solution(state, "System Support")
    return {
        "response": result["response"],
        "logs": ["System department checked"]
    }


def software_node(state: AgentState):
    result= generate_solution(state, "Software Support")
    return {
        "response": result["response"],
        "logs": ["Software department checked"]
    }


def general_node(state: AgentState):
    result= generate_solution(state, "General IT Support")
    return {
        "response": result["response"],
        "logs": ["General IT department checked"]
    }

def review_node(state: AgentState):
    result= generate_solution(state, "General IT Support")
    return {
        "response": "Your complaint requires further review.",
        "logs": ["Complaint sent for review"]
    }

# 7. Create graph
graph = StateGraph(AgentState)

graph.add_node("classify", classify_issue)
graph.add_node("network", network_node)
graph.add_node("system", system_node)
graph.add_node("software", software_node)
graph.add_node("general", general_node)
graph.add_node("review", review_node)



# 8. Define workflow
graph.add_edge(START, "classify")

graph.add_conditional_edges(
    "classify",
    router,
    {
        "network": "network",
        "system": "system",
        "software": "software",
        "general": "general",
        "review": "review"
    }
)

graph.add_edge("network", END)
graph.add_edge("system", END)
graph.add_edge("software", END)
graph.add_edge("general", END)
graph.add_edge("review", END)


# 9. Compile agent
app = graph.compile()


# 10. Take employee complaint
complaint = input("Enter your IT problem: ")

result = app.invoke({
     "complaint": complaint,
     "category": "",
     "response": "",
     "confidence": 0.0,
     "reason": "",
     "logs":[]
 })


 # 11. Display result
print("\n--- IT HELPDESK REPORT ---")
print("Complaint:", result["complaint"])
print("Category:", result["category"])
print("Solution:", result["response"])
print("reason:", result["reason"])
print("confidence:", result["confidence"])
print("\n--- EXECUTION LOGS ---")
for log in result["logs"]:
    print("-", log)
