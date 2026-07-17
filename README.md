# 🛠️ Multi-LLM Hardware Diagnostic & Repair Assistant

An enterprise-ready, provider-agnostic agentic workflow engineered to guide users through complex, multi-turn physical hardware troubleshooting sessions. 

---

## 🚀 Architectural Pillars

* **Dynamic Multi-LLM Provider Engine:** Built with a clean provider fallback hierarchy. The system automatically intercepts, initializes, and routes queries to whichever engine is registered locally in the system vault (**Gemini, OpenAI, Anthropic, Groq, or DeepSeek**).
* **Lazy Loading Architecture:** Third-party vendor SDKs are imported dynamically at execution time *only* if their respective OS vault key matches. This eliminates unnecessary package dependency overhead and prevents startup crashes.
* **State-Driven Workflow (LangGraph):** Employs an explicit graph architecture to decouple cognitive evaluation nodes from user-interaction layers, checkpointing data to prevent cyclic API loops.
* **Cryptographic Secret Isolation (OS Keyring):** Hardened against credential leaks by completely eliminating traditional plain-text `.env` files. Uses hardware-tied cryptographic isolation via the host operating system's vault.

---

## 🔑 Setup & Local Deployment

### 1. Initialize Environment

Choose the activation command based on your operating system:

```bash
# 1. Create a fresh Python virtual environment
python -m venv venv

# 2. Activate the environment (Mac/Linux)
source venv/bin/activate  

# 2. Activate the environment (Windows Command Prompt alternative)
# venv\Scripts\activate

# 3. Install core framework requirements
# Note: You only need to pip install the specific package for the provider you intend to use!
pip install streamlit langgraph langchain-core keyring pydantic langchain-google-genai
```

### 2. Seed Your OS Cryptographic Vault

Seed your preferred AI engine slot in your native OS hardware vault using your local terminal. Run the specific command matching your API key provider (make sure to replace the placeholder text with your actual secret key token):

```bash
# --- Option A: Gemini ---
python -c "import keyring; keyring.set_password('com.diyrepair.agent', 'gemini_api_key', 'YOUR_GEMINI_KEY')"

# --- Option B: OpenAI ---
python -c "import keyring; keyring.set_password('com.diyrepair.agent', 'openai_api_key', 'YOUR_OPENAI_KEY')"

# --- Option C: Anthropic (Claude) ---
python -c "import keyring; keyring.set_password('com.diyrepair.agent', 'anthropic_api_key', 'YOUR_ANTHROPIC_KEY')"

# --- Option D: Groq (Llama) ---
python -c "import keyring; keyring.set_password('com.diyrepair.agent', 'groq_api_key', 'YOUR_GROQ_KEY')"

# --- Option E: DeepSeek ---
python -c "import keyring; keyring.set_password('com.diyrepair.agent', 'deepseek_api_key', 'YOUR_DEEPSEEK_KEY')"
```

### 3. Launch the Platform

Run the main dashboard script to launch the local development server:

```bash
streamlit run app.py
```