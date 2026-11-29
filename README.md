# 🧠 Multi-Agent Research System

A research pipeline that searches the web, reads pages, writes a report, reviews it and rewrites it if the score is low. It is built with **LangGraph**, **LangChain** tools and **Streamlit**, and uses a **local LLM through Ollama**.

---

## 🎯 Overview

| Step | Node | What it does |
|------|------|--------------|
| 1 | **Search** | Gets up to 5 results from the Tavily API (title, URL, first 300 characters of content) |
| 2 | **Reader** | Scrapes the first 3 result URLs, keeping up to 3,000 characters per page. Pages that fail are skipped |
| 3 | **Writer** | Asks `llama3.2:3b` for a report from the search results and page text |
| 4 | **Critic** | Compares the report with the research, then returns a score out of 10 and a list of weaknesses |
| 5 | **Retry** | If the score is **below 7**, sends the draft and critique back to the Writer, at most **2 times** |

Search and Reader are fixed function calls. Only the Writer and Critic use the LLM, so one run makes between 2 and 6 model calls.

---

## 🔄 Workflow

```mermaid
flowchart TD
    START((START)) --> S["Search"]
    S --> R["Reader"]
    R --> W["Writer"]
    W --> C["Critic"]
    C -- "score < 7 and retries < 2" --> INC["Increment retry"]
    C -- "otherwise" --> DONE((END))
    INC --> W
```

`should_retry()` in `graph_pipeline.py` ends the run when:

- 2 retries have already happened, or
- the score is 7 or higher, or
- no score can be found in the critic's reply.

The report shown is always the **latest** draft, even if an earlier one scored higher.

---

## 📊 State

All nodes share one `ResearchState` dictionary. Each node returns only the keys it updates.

```python
class ResearchState(TypedDict, total=False):
    topic: str          # topic entered by the user
    search: str         # search results: titles, URLs, snippets
    reader: str         # text scraped from up to 3 pages
    writer: str         # latest report
    critic: str         # latest score and weaknesses
    retry_count: int    # retries so far
```

---

## 🗂️ File Structure

```
├── app.py              # Streamlit UI
├── graph_pipeline.py   # LangGraph nodes, edges and retry rule
├── agents.py           # search, reader, writer, critic and the Ollama call
├── tools.py            # web_search and scrape_url tools
├── requirements.txt    # Python dependencies
├── .gitignore
└── README.md
```

---

## 🚀 Setup

### Prerequisites

| Requirement | Notes |
|-------------|-------|
| Python 3.10 or newer | |
| [Ollama](https://ollama.com) | Runs the model on your machine |
| Tavily API key | From [tavily.com](https://tavily.com) |

### 1. Clone the repository

```bash
git clone https://github.com/rohitbedse/Multi-agent-research-system-main.git
cd Multi-agent-research-system-main
```

### 2. Create and activate a virtual environment

```bash
python -m venv myenv

# Windows
myenv\Scripts\activate

# macOS / Linux
source myenv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the model

```bash
ollama pull llama3.2:3b
```

### 5. Add your search key

Create a `.env` file in the project root:

```env
TAVILY_API_KEY=your_tavily_api_key
```

### 6. Run

Make sure Ollama is running (open the app, or run `ollama serve`), then:

```bash
streamlit run app.py
```

The app opens at **http://localhost:8501**. Enter a topic and click **Generate Report**.

---

## 📄 Output

- **Final Report:** the writer is asked for Introduction, Key Findings, Limitations and Challenges, and Conclusion.
- **Sources:** added by code from the search result URLs. It lists all results, including pages that were not scraped.
- **Critic Feedback:** `Score: N/10` followed by weaknesses.

The model may not always follow the requested format.

To keep review text out of the report, the code cuts the model's reply at the first line that starts like a score, strengths, weaknesses, verdict, recommendations, sources or references section.

---

## 🔧 Configuration

| Setting | File | Where | Default |
|---------|------|-------|---------|
| Model | `agents.py` | `"model"` | `llama3.2:3b` |
| Context window | `agents.py` | `num_ctx` | 8192 |
| Temperature | `agents.py` | `temperature` | 0.3 |
| Model timeout | `agents.py` | `timeout=600` | 600 s |
| Pages scraped | `agents.py` | `urls[:3]` | 3 |
| Search results | `tools.py` | `max_results=5` | 5 |
| Characters per page | `tools.py` | `[:3000]` | 3,000 |
| Scrape timeout | `tools.py` | `timeout=8` | 8 s |
| Score threshold | `graph_pipeline.py` | `< 7` | 7 |
| Maximum retries | `graph_pipeline.py` | `>= 2` | 2 |

The function that calls Ollama is still named `call_github_model` from an earlier version.

---

## ⚠️ Error Handling

| Situation | Behaviour |
|-----------|-----------|
| Ollama is not running, times out or returns an HTTP error | The run stops with an error |
| A page fails to load or returns an HTTP error | The page is skipped |
| No page can be read | The Reader returns `No page could be read.` and the Writer still gets the search snippets |
| No score found in the critic's reply | The run ends without a retry |
| Tavily request fails | Not handled; the run stops with an error |

---

## 🐛 Troubleshooting

| Problem | Fix |
|---------|-----|
| Connection refused on port 11434 | Start Ollama |
| Model not found | Run `ollama pull llama3.2:3b` |
| Slow or out of memory | Set `num_ctx` to 4096 and scrape fewer pages |
| Search fails | Check `TAVILY_API_KEY` in `.env` |
| Port 8501 is busy | `streamlit run app.py --server.port 8502` |

---

## 🔍 Known Limitations

- A 3B model can state unsupported facts and may score its own work generously. Check important claims against the sources.
- Page text can include menus and other clutter, which uses up the character limit.
- Scraped text goes straight into the prompt, so instructions hidden in a web page could affect the output.

---

## 🚀 Future Improvements

- [ ] Cleaner article text extraction
- [ ] Keep the highest-scoring draft
- [ ] Show progress for each step in the UI
- [ ] Export to PDF or DOCX

---

## 📄 License

MIT License

---

**Built with LangGraph · LangChain · Streamlit · Ollama**
