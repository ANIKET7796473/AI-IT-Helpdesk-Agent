from langgraph.graph import StateGraph, START, END
from langgraph.graph import MessagesState
from pydantic import BaseModel,Field
from typing import Literal
from langchain_ollama import ChatOllama
from typing import Annotated
import operator
from langgraph.types import interrupt,Command
from langgraph.checkpoint.memory import InMemorySaver
from evaluation import evaluation_report
import time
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
    reason:str
class HelpdeskSolution(BaseModel):
    possible_reason: str
    troubleshooting_steps: list[str] = Field(min_length=3, max_length=3)
    contact_it_support: str

structured_llm = llm.with_structured_output(
    ComplaintClassification,
    method="json_schema"
)

solution_llm = llm.with_structured_output(
    HelpdeskSolution,
    method="json_schema"
)
# 2. Define agent state
class AgentState(MessagesState):
    complaint: str
    category: str
    response: str
    reason:str
    rule_category: str
    logs:Annotated[list[str],operator.add]
    human_decision: str
    approved_category: str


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

    
    Return the category and a short reason.
    """

    result = structured_llm.invoke(prompt)
    print("LLM category:", result.category)
    print("Rule category:", rule_based_classifier(state["complaint"]))
    #print("Rule category:", "system")
    
    print("category",result.category)
    print("reason",result.reason)
    return{
        "category": result.category,
        "reason":   result.reason,
        "rule_category": rule_based_classifier(state["complaint"])
        #"rule_category": "system"
    }

# 4. Router function
def router(state: AgentState):
    if state["category"]!=state["rule_category"]:
        return "review"
    return state["category"]

def human_router(state:AgentState):
    if state["human_decision"]=="reject":
        return "end"
    if state["approved_category"] not in ["network","system","software","general"]:
        return "end"
    return state["approved_category"] 
def rule_based_classifier(complaint):

    complaint = complaint.lower()
    if any(word in complaint for word in ["wifi", "wi-fi", "internet", "router", "network"]):
        return "network"

    elif any(word in complaint for word in ["laptop", "computer", "keyboard", "mouse"]):
        return "system"

    elif any(word in complaint for word in ["python", "software", "application", "app"]):
        return "software"
    

    
    else:
        return "general"
# 5. Common solution generator


def generate_solution(state: AgentState, department: str):

    prompt = f"""
    You are an IT Helpdesk Assistant.

    Complaint: {state['complaint']}
    Department: {department}

    Provide:
    - One possible reason.
    - Exactly 3 troubleshooting steps.
    - One contact support instruction.

    Use simple English.
    """

    result = solution_llm.invoke(prompt)

    response = f"""
Possible reason:
{result.possible_reason}

Troubleshooting steps:
1. {result.troubleshooting_steps[0]}
2. {result.troubleshooting_steps[1]}
3. {result.troubleshooting_steps[2]}

Contact IT support:
{result.contact_it_support}
"""

    return {"response": response.strip()}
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
    human_response = interrupt({
        "message": "Human review required",
        "complaint":state["complaint"],
        "llm_category":state["category"],
        "rule_category":state["rule_category"],
        "question": "Approve or correct the category?"
    })
    if human_response["decision"] == "reject":
            return {
                "human_decision": "reject",
                "approved_category": "",
                "response": "Complaint rejected. Please review the complaint again.",
                "logs": ["Human rejected the classification"]
            }
    return{
        "human_decision": human_response["decision"],
        "approved_category": human_response["approved_category"],
        "logs": ["Human review completed"]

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
graph.add_conditional_edges(
    "review",
    human_router,
    {
        "network": "network",
        "system": "system",
        "software": "software",
        "general": "general",
        "end": END
    }
)


# 9. Compile agent
memory=InMemorySaver()
app=graph.compile(checkpointer=memory)

# 10. Take employee complaint
complaint = input("Enter your IT problem: ")
config = {
    "configurable": {
        "thread_id": "employee_001"
    }
}
start_time = time.perf_counter()
result = app.invoke({
     "complaint": complaint,
     "category": "",
     "response": "",
     "reason": "",
     "logs":[],
     "rule_category": "",
     "human_decision": "",
     "approved_category": ""
 },config=config)

if app.get_state(config).next:
    decision = input("Approve or reject? ").lower()

    category = input("Enter approved category: ").lower() if decision == "approve" else ""

    result = app.invoke(
        Command(resume={
            "decision": decision,
            "approved_category": category
        }),
        config=config
    )
end_time = time.perf_counter()

response_time = end_time - start_time

print(f"Response Time: {response_time:.2f} seconds")
expected_category = input("Enter the correct expected category: ").lower()

evaluation_report(result, expected_category, response_time)
 # 11. Display result
print("\n--- IT HELPDESK REPORT ---")
print("Complaint:", result["complaint"])
print("Category:", result["approved_category"] or result["category"])
print("Solution:", result["response"])
print("reason:", result["reason"])
print("\n--- EXECUTION LOGS ---")
for log in result["logs"]:
    print("-", log)
