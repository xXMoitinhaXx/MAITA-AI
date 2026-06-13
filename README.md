# 🤖 Ollama Desktop Agent

A local AI desktop assistant built with **Python + PyQt6 + Ollama**. Chat with any model you have locally, and give it real tools — file access and web search — all running on your machine, no cloud required.


![PyQt6](https://img.shields.io/badge/UI-PyQt6-green)
![Ollama](https://img.shields.io/badge/Backend-Ollama-orange)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## Features

- **Desktop chat UI** — clean, responsive interface with streaming token output
- **Model selector** — switch between any locally installed Ollama model on the fly
- **Agent with tool calling** — the model can use real tools:
  - 📄 Read files
  - ✏️ Write files
  - 📁 List directories
  - 🌐 Search the web (via DuckDuckGo, no API key needed)
- **Multi-round tool use** — the agent can chain multiple tool calls to complete complex tasks
- **Full conversation history** — context is maintained across turns
- **New conversation** button to reset anytime

---

## Requirements

- Python 3.11+
- [Ollama](https://ollama.com) installed and running
- At least one model pulled (e.g. `ollama pull llama3.2`)

---

## Installation

```bash
# 1. Clone the repo
git clone https://github.com/your-username/ollama-desktop-agent.git
cd ollama-desktop-agent

# 2. Create a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
.venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Make sure Ollama is running
ollama serve

# 5. Pull a model (if you haven't already)
ollama pull llama3.2

# 6. Run the app
python main.py
```

---

## Project Structure

```
ollama-desktop-agent/
├── main.py                     # Entry point
├── requirements.txt
├── agent/
│   ├── agent.py                # Core agent
└── ui/
    ├── main_window.py          # Main PyQt6 window + sidebar
    └── chat_widget.py          # Chat area with streaming bubbles
```

---

## Adding New Tools

1. Create a new file in `agent/tools/`, e.g. `agent/tools/my_tool.py`
2. Define your function and a `MY_TOOLS` list with the schema (same pattern as `file_tools.py`)
3. Import and add it to `ALL_TOOLS` in `agent/tools/__init__.py`

The agent will automatically discover and use the new tool.

---

## Tech Stack

| Layer | Library |
|---|---|
| UI | PyQt6 |
| LLM Backend | Ollama (official Python SDK) |
| Web Search | duckduckgo-search |
| Tool Calling | Ollama native function calling |

---

## License

MIT
