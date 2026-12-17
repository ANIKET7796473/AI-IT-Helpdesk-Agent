# 🤖 AI-Powered IT Helpdesk Agent

An AI-powered IT Helpdesk Automation Agent built using **Python, LangGraph, LangChain, Ollama and Pydantic**. The system classifies employee IT complaints, determines the appropriate support department and generates troubleshooting solutions using a local Large Language Model (LLM).

## 🚀 Project Overview

The IT Helpdesk Agent automates the initial IT support process. Employees can submit technical complaints, and the AI classifies them into appropriate categories and routes them to specialized support nodes.

The project uses **LangGraph** to manage the workflow, state and conditional routing.

## ✨ Features

- **AI-Based Complaint Classification:** Classifies IT issues into Network, System, Software and General categories.
- **Structured Output:** Uses Pydantic to validate classification results.
- **Confidence-Based Routing:** Routes low-confidence classifications to a review node.
- **Conditional Routing:** Directs complaints to the appropriate department.
- **Specialized Support Nodes:** Network Support, System Support, Software Support and General IT Support.
- **LLM-Powered Solutions:** Generates troubleshooting instructions using Qwen3.
- **State Management:** Uses TypedDict and LangGraph StateGraph.
- **Reducer-Based Logging:** Uses Annotated and operator.add to collect execution logs.
- **Conversational Development:** Initial implementation of MessagesState and a chatbot node.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangGraph | Workflow orchestration |
| LangChain | LLM integration |
| Ollama | Local LLM execution |
| Qwen3 4B | Language model |
| Pydantic | Structured output validation |
| TypedDict | State definition |

## 🏗️ Architecture

```text
             Employee Complaint
                     |
                     v
              Classification Node
                     |
                     v
              Confidence Check
                     |
              Conditional Router
                     |
       +-------------+-------------+
       |             |             |
       v             v             v
    Network        System       Software
    Support        Support       Support
       |             |             |
       +-------------+-------------+
                     |
                     v
               General / Review
                     |
                     v
              Troubleshooting
                  Response
                     |
                     v
                    END
```

## 📂 Project Structure

```text
AI-IT-Helpdesk-Agent/
│
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
└── .venv/              # Excluded from Git
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/ANIKET7796473/AI-IT-Helpdesk-Agent.git
```

### 2. Navigate to the project folder

```bash
cd AI-IT-Helpdesk-Agent
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Install and run Ollama

Download Ollama from:

https://ollama.com/

Download the Qwen3 model:

```bash
ollama pull qwen3:4b
```

Make sure Ollama is running locally.

### 7. Run the application

```bash
python main.py
```

## 💡 Example Input

```text
My laptop has become very slow.
Whenever I open multiple applications,
it hangs frequently and sometimes freezes.
```

## 📌 Example Output

```text
--- IT HELPDESK REPORT ---

Category: system

Confidence: 0.95

Reason:
The complaint describes a laptop performance issue.

Solution:
Possible reason:
Low RAM or excessive background processes.

Troubleshooting steps:
1. Open Task Manager.
2. Check CPU and RAM usage.
3. Close unnecessary applications.

Contact IT support:
Contact IT support if the issue continues.

--- EXECUTION LOGS ---
- System department checked
```

*The output above is illustrative; actual LLM responses may differ.*

## 🔮 Future Enhancements

The project is actively being developed. Planned improvements include:

- Conversational AI using MessagesState and add_messages.
- Persistent conversation memory using checkpointers and thread_id.
- Advanced multi-agent architecture with a supervisor agent.
- Tool calling for real IT diagnostics.
- Human-in-the-loop approval.
- Self-correction and retry mechanisms.
- RAG integration with IT documentation.
- Parallel execution for CPU, RAM and disk diagnostics.
- LangSmith monitoring and evaluation.
- FastAPI backend and frontend integration.

## 🎯 Learning Objectives

This project demonstrates practical implementation of:

- Agentic AI workflows.
- LangGraph state management.
- LLM integration.
- Structured output.
- Conditional routing.
- Reducers and execution logs.
- Local LLM deployment.

## 👨‍💻 Author

**Aniket Kolekar**

Generative AI Engineer | LLM Engineer | Agentic AI Developer

GitHub: https://github.com/ANIKET7796473

---

⭐ If you find this project useful, consider giving it a star!
