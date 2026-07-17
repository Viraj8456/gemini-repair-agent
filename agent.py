import os
import keyring
from typing import TypedDict, List, Dict, Any
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import InMemorySaver  

# ==========================================
# 0. UNIVERSAL SECURE KEY EXTRACTION MATRIX
# ==========================================
gemini_key = keyring.get_password("com.diyrepair.agent", "gemini_api_key")
openai_key = keyring.get_password("com.diyrepair.agent", "openai_api_key")
anthropic_key = keyring.get_password("com.diyrepair.agent", "anthropic_api_key")
groq_key = keyring.get_password("com.diyrepair.agent", "groq_api_key")
deepseek_key = keyring.get_password("com.diyrepair.agent", "deepseek_api_key")

llm = None

# Dynamic Provider Resolution with Lazy Loading (No broad dependencies required!)
if gemini_key:
    from langchain_google_genai import ChatGoogleGenerativeAI  # <-- Imported on demand!
    os.environ["GEMINI_API_KEY"] = gemini_key
    llm = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite", temperature=1.0)
    print("\n[DEBUG] 🔒 Engine Active: Gemini 3.1 Flash-Lite")

elif openai_key:
    from langchain_openai import ChatOpenAI  # <-- Imported on demand!
    os.environ["OPENAI_API_KEY"] = openai_key
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    print("\n[DEBUG] 🔒 Engine Active: OpenAI GPT-4o-Mini")

elif anthropic_key:
    from langchain_anthropic import ChatAnthropic  # <-- Imported on demand!
    os.environ["ANTHROPIC_API_KEY"] = anthropic_key
    llm = ChatAnthropic(model="claude-3-5-sonnet-latest", temperature=0.7)
    print("\n[DEBUG] 🔒 Engine Active: Anthropic Claude 3.5 Sonnet")

elif groq_key:
    from langchain_groq import ChatGroq  # <-- Imported on demand!
    os.environ["GROQ_API_KEY"] = groq_key
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.7)
    print("\n[DEBUG] 🔒 Engine Active: Groq Llama 3.3")

elif deepseek_key:
    from langchain_openai import ChatOpenAI  # <-- Imported on demand!
    llm = ChatOpenAI(
        model="deepseek-chat", 
        api_key=deepseek_key, 
        base_url="https://api.deepseek.com/v1", 
        temperature=0.7
    )
    print("\n[DEBUG] 🔒 Engine Active: DeepSeek V4")

else:
    print("\n[DEBUG] ⚠️ CONFIG ALERT: No keys found in 'com.diyrepair.agent'. UI idling.")

# ==========================================
# 1. GRAPH STATE & STRUCTURED OUTBOUND SCHEMAS
# ==========================================
class RepairState(TypedDict):
    device_name: str
    symptoms: str
    diagnostic_history: List[Dict[str, Any]]
    current_hypothesis: str
    next_step_instruction: str
    user_measurement: str
    issue_isolated: bool

class AnalysisOutput(BaseModel):
    hypothesis: str = Field(description="Your current engineering hypothesis regarding the fault.")
    isolated: bool = Field(description="Set to True only if the root cause is isolated and verified.")

# ==========================================
# 2. STATE REASONING NODES
# ==========================================
def analyze_and_retrieve_node(state: RepairState):
    if not llm:
        return {"current_hypothesis": "Engine Awaiting Key Registration...", "issue_isolated": False}
        
    prompt = ChatPromptTemplate.from_template(
        "You are an expert hardware diagnostic agent.\n"
        "Device: {device_name}\n"
        "Initial Symptoms: {symptoms}\n"
        "History of tests completed so far: {diagnostic_history}\n"
        "Latest user physical reading/measurement: {user_measurement}\n\n"
        "Analyze the data. Formulate your hypothesis and determine if the physical fault is fully isolated."
    )
    
    structured_llm = llm.with_structured_output(AnalysisOutput)
    chain = prompt | structured_llm
    
    result = chain.invoke({
        "device_name": state["device_name"],
        "symptoms": state["symptoms"],
        "diagnostic_history": state["diagnostic_history"],
        "user_measurement": state.get("user_measurement", "None yet")
    })
    
    return {
        "current_hypothesis": result.hypothesis,
        "issue_isolated": result.isolated
    }

def generate_test_node(state: RepairState):
    if not llm:
        return {"next_step_instruction": "Please open your local terminal and seed a supported provider key."}
        
    if state["issue_isolated"]:
        prompt = ChatPromptTemplate.from_template(
            "The engineering fault has been successfully isolated for the {device_name}.\n"
            "Isolated Fault Diagnosis: {current_hypothesis}\n"
            "Diagnostic History: {diagnostic_history}\n\n"
            "Provide a highly detailed, practical, step-by-step technical repair solution to fix this issue. "
            "List the exact tools needed, cleaning/lubrication procedures, or component replacement steps clearly."
        )
    else:
        prompt = ChatPromptTemplate.from_template(
            "Based on the current hypothesis: '{current_hypothesis}' for the {device_name}.\n"
            "Provide a single, clear, actionable diagnostic step for the human user to perform with their tools "
            "(e.g., multimeter, visual check). Keep instructions highly specific and concise."
        )
    
    chain = prompt | llm
    response = chain.invoke({
        "current_hypothesis": state["current_hypothesis"], 
        "device_name": state["device_name"],
        "diagnostic_history": state["diagnostic_history"]
    })
    
    content = response.content if hasattr(response, 'content') else response
    if isinstance(content, list):
        text_content = "".join([
            block.get("text", "") for block in content 
            if isinstance(block, dict) and block.get("type") == "text"
        ])
    else:
        text_content = str(content)
        
    if state["issue_isolated"]:
        return {"next_step_instruction": f"🔧 FIXED REPAIR GUIDE:\n\n{text_content.strip()}"}
    
    return {"next_step_instruction": text_content.strip()}

# ==========================================
# 3. ENGINE GRAPH COMPILATION
# ==========================================
builder = StateGraph(RepairState)
builder.add_node("analyze", analyze_and_retrieve_node)
builder.add_node("generate_test", generate_test_node)

builder.set_entry_point("analyze")
builder.add_edge("analyze", "generate_test")
builder.add_edge("generate_test", END)

repair_agent = builder.compile(checkpointer=InMemorySaver())