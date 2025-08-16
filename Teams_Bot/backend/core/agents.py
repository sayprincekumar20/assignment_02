import os
from typing import Optional, List
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from django.conf import settings

from .models import ApplicationCatalog, InstallLog   
from .sn_excel import append_request

GROQ_API_KEY = settings.GROQ_API_KEY
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is not set in the environment variables.")

#----------Tools for the Agent-------------------
@tool
def list_apps_tool(dummy: str = "") -> str:
    """List available applications and their versions."""
    apps= ApplicationCatalog.objects.order_by("app_name")
    out= []
    for app in apps:
         out.append(f"{app.app_name}: {', '.join(app.version_list())}")
    return "\n".join(out) if out else "No apps."    

@tool
def install_app_tool(input: dict) -> str:
    """
    Install (simulate) an application by updating Excel + logging.
    input: {"app_name" : "...", "version": "...", "note":"..."}
    """

    app_name= input.get("app_name")
    version= input.get("version")
    note= input.get("note", "")
    if not app_name or not version:
        return "Please provide app_name and version."
    
    app= ApplicationCatalog.objects.filter(app_name=app_name).first()
    if not app:
        return f"Application '{app_name}' not found."
    if version not in app.version_list():
        return f"Version '{version}' not available for '{app_name}'. Available versions: {app.version_list()}"
    
    req_id = append_request(note or f"Install {app_name} {version}", app_name, version, status="Installed")
    InstallLog.objects.create(user_prompt=note, app=app, version=version, status="Installed")
    return f"Installed (simulated) {app_name} {version}. Request #{req_id}"


@tool
def show_logs_tool(app_name: Optional[str] = None) -> str:
    """Show recent install logs. Optional filter by app_name."""
    qs = InstallLog.objects.select_related("app").order_by("-timestamp")[:200]
    if app_name:
        qs = qs.filter(app__app_name=app_name)
    lines = []
    for l in qs:
        app = l.app.app_name if l.app else "-"
        lines.append(f"[{l.timestamp}] {app} {l.version} — {l.status} — {l.user_prompt}")
    return "\n".join(lines) if lines else "No logs yet."

#----------Agent (tool-calling, single entry)----------------
def build_agent()-> AgentExecutor:
    model = ChatGroq(
        model="gemma2-9b-it",  # Groq chat model you have access to
        temperature=0.2,
        groq_api_key=GROQ_API_KEY,
    )
    tools= [list_apps_tool, install_app_tool, show_logs_tool]

    # System prompt: instruct the model to either answer or call tools
    system= """ you are an enterprise assistant.
    - If the user asks general knowledge questions, answer them directly.
    - If the user asks about apps or versions, call `list_apps_tool`.
    - If the user asks to install something (or UI triggers install), call `install_app_tool`.
    - If the user wants history answer; call`show_logs_tool`.
    - If the user asks about your capabilities, tell them you can list apps, install apps, and show logs.
    - If the user asks about your tools, list them.
    Always return a consise, helpful answer; use tools when needed.
    """

    # Prompt template for the agent
    prompt = ChatPromptTemplate.from_messages([
        ("system", system),
        MessagesPlaceholder("chat_history"), 
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
 
    ])
    agent = create_tool_calling_agent(model, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=False)

# A simple shared builder
AGENT_EXECUTER= None
def get_agent() -> AgentExecutor:
    global AGENT_EXECUTER
    if not AGENT_EXECUTER:
        AGENT_EXECUTER = build_agent()
    return AGENT_EXECUTER