import streamlit as st
import uuid
from agent import repair_agent

# Set up page configurations
st.set_page_config(page_title="Hardware Diagnostic Assistant", page_icon="🛠️", layout="wide")

st.title("🛠️ DIY Hardware Diagnostic & Repair Assistant")
st.caption("Powered by LangGraph Persistent Threads & Gemini 3.1 Flash-Lite")

# Initialize persistent session configurations across browser reloads
if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = str(uuid.uuid4())
if "agent_state" not in st.session_state:
    st.session_state["agent_state"] = {
        "device_name": "",
        "symptoms": "",
        "diagnostic_history": [],
        "current_hypothesis": "Awaiting device parameters...",
        "next_step_instruction": "Please fill out the device data sidebar to begin initialization.",
        "user_measurement": "",
        "issue_isolated": False
    }

# ==========================================
# SIDEBAR CONTROL PANELS
# ==========================================
with st.sidebar:
    st.header("1. Device Setup")
    device = st.text_input("Device Name", placeholder="e.g., 7W LED Emergency Light", 
                            disabled=st.session_state["agent_state"]["device_name"] != "")
    symptoms = st.text_area("Initial Symptoms", placeholder="e.g., won't turn on, smells burnt", 
                             disabled=st.session_state["agent_state"]["device_name"] != "")
    
    if st.button("Initialize Diagnostic Session", disabled=st.session_state["agent_state"]["device_name"] != ""):
        if device and symptoms:
            # Load initial settings into session memory
            st.session_state["agent_state"]["device_name"] = device
            st.session_state["agent_state"]["symptoms"] = symptoms
            
            # Formulate the target thread configuration dictionary
            config = {"configurable": {"thread_id": st.session_state["thread_id"]}}
            
            # Execute initial graph activation turn
            output = repair_agent.invoke(st.session_state["agent_state"], config)
            st.session_state["agent_state"].update(output)
            st.rerun()
        else:
            st.warning("Please provide both a device identifier and diagnostic symptom description.")
            
    st.divider()
    st.caption(f"**Active Session Thread ID:** \n`{st.session_state['thread_id']}`")
    
    if st.button("Reset Session & Purge State"):
        st.session_state.clear()
        st.rerun()

# ==========================================
# MAIN DASHBOARD INTERFACE
# ==========================================
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("Current Engineering Diagnosis")
    
    # Display Status Badge
    if st.session_state["agent_state"]["issue_isolated"]:
        st.success("🎯 ROOT FAULT ISOLATED")
    elif st.session_state["agent_state"]["device_name"] != "":
        st.info("⚡ ACTIVE TESTING PHASE")
    else:
        st.warning("💤 ENGINE IDLE")
        
    st.metric(label="Device Under Test", value=st.session_state["agent_state"]["device_name"] or "None Loaded")
    
    st.markdown("### Current System Hypothesis")
    st.info(st.session_state["agent_state"]["current_hypothesis"])
    
    st.markdown("### Next Required Engineering Action")
    st.warning(st.session_state["agent_state"]["next_step_instruction"])

with col2:
    st.subheader("Telemetry & Interaction Log")
    
    # Render Diagnostic Turn Input Layout if session is active and unresolved
    if st.session_state["agent_state"]["device_name"] != "" and not st.session_state["agent_state"]["issue_isolated"]:
        with st.form("measurement_form", clear_on_submit=True):
            user_input = st.text_input("Enter your tool/multimeter reading below:", placeholder="e.g., 0V at charging rail, resistance is infinity")
            submit = st.form_submit_button("Submit Telemetry To Agent")
            
            if submit and user_input:
                # Append information into execution history array
                st.session_state["agent_state"]["diagnostic_history"].append({
                    "instruction_given": st.session_state["agent_state"]["next_step_instruction"],
                    "result_obtained": user_input
                })
                st.session_state["agent_state"]["user_measurement"] = user_input
                
                # Point to the persistent thread checkpoint storage bucket
                config = {"configurable": {"thread_id": st.session_state["thread_id"]}}
                
                # Invoke graph using memory history
                output = repair_agent.invoke(st.session_state["agent_state"], config)
                st.session_state["agent_state"].update(output)
                st.rerun()
                
    # Historical Trace Visualization Container
    if st.session_state["agent_state"]["diagnostic_history"]:
        st.markdown("#### Completed Testing Sequence History")
        for idx, entry in enumerate(reversed(st.session_state["agent_state"]["diagnostic_history"])):
            with st.expander(f"Step {len(st.session_state['agent_state']['diagnostic_history']) - idx}: Completed Action", expanded=True):
                st.markdown(f"**Instruction Handed Out:** \n*{entry['instruction_given']}*")
                st.markdown(f"**Telemetry Logged By User:** \n`{entry['result_obtained']}`")