# 🧠 Multi-Agent Research System

A **multi-agent AI research pipeline** that automates web research, content extraction, report generation, and quality-controlled iteration — built with **LangGraph**, **LangChain**, and **Streamlit**.

---

## 🎯 Overview

The system orchestrates four specialised agents through a LangGraph state machine to produce high-quality research reports on any user-supplied topic.

| Step | Agent | What it does |
|------|-------|--------------|
| 1 | **Search** | Queries the web via the Tavily API and returns the top 5 results (titles, URLs, snippets) |
| 2 | **Reader** | Extracts the first URL from the search results and scrapes clean text (≤ 3 000 chars) |
| 3 | **Writer** | Combines search snippets + scraped content and calls GPT-4o-mini to generate a structured research report |
| 4 | **Critic** | Evaluates the report on a 0–10 scale, listing strengths, weaknesses, and a verdict |
| 5 | **Retry Loop** | If the critic scores the report **< 7** _and_ fewer than **2 retries** have occurred, the pipeline loops back to the Writer for another attempt |

### Key Features

- ✅ **Automated End-to-End Pipeline** — from topic input to polished report
- ✅ **Quality-Gated Iteration** — conditional retry loop ensures minimum quality
- ✅ **Real-Time Web Search** — Tavily API for up-to-date information
- ✅ **Smart Scraping** — BeautifulSoup extracts clean body text, stripping scripts/styles/nav/footer
- ✅ **GitHub Models API** — uses Azure-hosted `gpt-4o-mini` (free tier available)
- ✅ **Configurable Thresholds** — easily adjust score threshold, max retries, and search count
- ✅ **Streamlit UI** — single-page dashboard for topic input and result viewing

---

## 🔄 Workflow Diagram

The Mermaid diagram below is the **exact graph** compiled by `build_graph()` in `graph_pipeline.py`.  
Edges are annotated to show which are **sequential** (always taken), which are **conditional** (taken only when a condition is met), and where the **iterative retry loop** lives.

```mermaid
flowchart TD
    START((▶ START)) -->|"entry point"| S

    S["🔍 Search Node<br/><i>run_search(topic)</i>"]
    R["📖 Reader Node<br/><i>run_reader(search)</i>"]
    W["✍️ Writer Node<br/><i>writer_chain_fn(topic, research)</i>"]
    C["🧪 Critic Node<br/><i>critic_chain_fn(report)</i>"]
    INC["🔁 Increment Retry<br/><i>retry_count += 1</i>"]
    DONE((✅ END))

    S -->|"sequential edge"| R
    R -->|"sequential edge"| W
    W -->|"sequential edge"| C

    C -- "conditional edge<br/>score < 7 AND retry_count < 2" --> INC
    C -- "conditional edge<br/>score ≥ 7 OR retry_count ≥ 2" --> DONE

    INC -->|"sequential edge<br/>(iterative loop back)"| W

    style START fill:#10b981,stroke:#059669,color:#fff
    style DONE  fill:#ef4444,stroke:#dc2626,color:#fff
    style S     fill:#3b82f6,stroke:#2563eb,color:#fff
    style R     fill:#8b5cf6,stroke:#7c3aed,color:#fff
    style W     fill:#f59e0b,stroke:#d97706,color:#fff
    style C     fill:#ec4899,stroke:#db2777,color:#fff
    style INC   fill:#6366f1,stroke:#4f46e5,color:#fff
```

### Edge Legend

| Edge Type | Meaning | Example |
|-----------|---------|---------|
| **Sequential** | Always taken — `add_edge(A, B)` | `search → reader → writer → critic` |
| **Conditional** | Taken only when a predicate is satisfied — `add_conditional_edges()` | Critic → Increment Retry _or_ END |
| **Iterative Loop** | A sequential edge that points _backward_ in the graph, creating a cycle | `increment_retry → writer` (retry loop) |

> **How the retry loop works:** After the Critic scores the report, `should_retry()` checks two conditions:
> 1. `retry_count < 2` — has the pipeline retried fewer than 2 times?
> 2. `score < 7` — did the Critic score the report below 7?
>
> If **both** are true → route to `increment_retry` → loop back to `writer`.  
> Otherwise → route to `END`.

---

## 🏗️ Architecture

### System Components

```
┌──────────────────────────────────────────────────────┐
│           STREAMLIT UI  (app.py)                     │
│  ┌────────────────────────────────────────────────┐  │
│  │ text_input  ➜  "Generate Report" button        │  │
│  └───────────────────────┬────────────────────────┘  │
│                          │                           │
├──────────────────────────▼───────────────────────────┤
│       LANGGRAPH STATE MACHINE  (graph_pipeline.py)   │
│                                                      │
│  ResearchState {topic, search, reader, writer,       │
│                 critic, retry_count}                  │
│                                                      │
│  Nodes: search → reader → writer → critic            │
│         ↑                              │             │
│         └── increment_retry ◄──────────┘  (if retry) │
│                                                      │
├──────────────────────────────────────────────────────┤
│       AGENTS  (agents.py)                            │
│  ┌────────────┐ ┌──────────────┐ ┌───────────────┐  │
│  │ run_search │ │ run_reader   │ │ writer_chain  │  │
│  │  (Tavily)  │ │ (scrape_url) │ │   _fn (LLM)  │  │
│  └────────────┘ └──────────────┘ └───────────────┘  │
│                   ┌───────────────┐                  │
│                   │ critic_chain  │                  │
│                   │   _fn (LLM)   │                  │
│                   └───────────────┘                  │
├──────────────────────────────────────────────────────┤
│       TOOLS  (tools.py)                              │
│  @tool web_search  — Tavily API (5 results)          │
│  @tool scrape_url  — GET + BeautifulSoup (3k chars)  │
├──────────────────────────────────────────────────────┤
│       EXTERNAL SERVICES                              │
│  • Tavily Search API        (web search)             │
│  • GitHub Models / Azure    (gpt-4o-mini inference)  │
└──────────────────────────────────────────────────────┘
```

### File Structure

```
Multi-agent-research-system/
│
├── app.py                # Streamlit UI — topic input, report & feedback display
├── graph_pipeline.py     # LangGraph state machine — nodes, edges, conditional retry
├── agents.py             # Agent functions — search, read, write, critique + LLM call
├── tools.py              # LangChain @tool functions — web_search, scrape_url
├── requirements.txt      # Python dependencies
├── .env                  # API keys (GITHUB_TOKEN, TAVILY_API_KEY)  ← git-ignored
├── .gitignore
└── README.md             # ← you are here
```

---

## 📊 State Management

The entire pipeline shares a single `ResearchState` dictionary that flows through every node:

```python
class ResearchState(TypedDict, total=False):
    topic: str          # Original research topic entered by user
    search: str         # Tavily search results (titles + URLs + snippets)
    reader: str         # Scraped web-page text (≤ 3 000 chars)
    writer: str         # Generated research report
    critic: str         # Critic feedback including Score: X/10
    retry_count: int    # Number of writer→critic retries completed
```

Each node returns **only the keys it updates**; untouched keys carry forward automatically.

---

## 🚀 Setup & Installation

### Prerequisites

| Requirement | Notes |
|-------------|-------|
| Python 3.9+ | Tested on 3.10 / 3.11 |
| GitHub Personal Access Token | For GitHub Models API (Azure endpoint) |
| Tavily API Key | Free tier available at [tavily.com](https://tavily.com) |

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/Multi-agent-research-system.git
cd Multi-agent-research-system
```

### 2. Create & Activate Virtual Environment

```bash
python -m venv myenv

# Windows
myenv\Scripts\activate

# macOS / Linux
source myenv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

Create a `.env` file in the project root:

```env
GITHUB_TOKEN=your_github_personal_access_token
TAVILY_API_KEY=your_tavily_api_key
```

| Key | Where to get it |
|-----|-----------------|
| `GITHUB_TOKEN` | [GitHub → Settings → Developer Settings → Personal Access Tokens](https://github.com/settings/tokens). Enable GitHub Models access. |
| `TAVILY_API_KEY` | [tavily.com](https://tavily.com) — sign up and copy the API key from the dashboard. |

### 5. Run the Application

```bash
streamlit run app.py
```

Opens at **http://localhost:8501**.

---

## 📖 Usage

1. **Enter a research topic** — e.g. _"Latest advances in CRISPR gene therapy"_
2. **Click "Generate Report"**
3. **Wait** — the pipeline searches, reads, writes, critiques, and optionally iterates
4. **View results**:
   - 📄 **Final Report** — structured with Introduction, Key Findings, Conclusion, Sources
   - 🧪 **Critic Feedback** — score, strengths, weaknesses, verdict

### Example Walk-Through

```
Topic: "Latest advances in CRISPR gene therapy"

 ► Search Node    → 5 results from Tavily (titles, URLs, snippets)
 ► Reader Node    → scrapes first URL → 3 000 chars of clean text
 ► Writer Node    → GPT-4o-mini generates structured report (attempt 1)
 ► Critic Node    → Score: 5/10  →  "needs more depth"
   ↓ conditional: 5 < 7 AND retry_count(0) < 2  →  RETRY
 ► Increment      → retry_count = 1
 ► Writer Node    → GPT-4o-mini generates improved report (attempt 2)
 ► Critic Node    → Score: 8/10  →  "solid research"
   ↓ conditional: 8 ≥ 7  →  END
 ✅ Final report displayed in Streamlit
```

---

## 🔧 Configuration

All thresholds and tunables live in the source files and are easy to adjust:

| What | File | Line | Default |
|------|------|------|---------|
| Max retries | `graph_pipeline.py` | `if retry_count >= 2` | **2** |
| Quality threshold | `graph_pipeline.py` | `if score < 7` | **7** |
| Search results count | `tools.py` | `max_results=5` | **5** |
| Scrape char limit | `tools.py` | `[:3000]` | **3 000** |
| Scrape timeout | `tools.py` | `timeout=8` | **8 s** |
| LLM model | `agents.py` | `"model": "gpt-4o-mini"` | **gpt-4o-mini** |
| Report structure | `agents.py` | `writer_chain_fn()` prompt | Intro / Key Findings / Conclusion / Sources |

---

## 🛠️ API Integrations

### Tavily Search API (`tools.py`)

- **Purpose**: Real-time web search
- **Usage**: `web_search(query)` → top 5 results (title, URL, snippet)
- **Rate Limit**: Depends on plan (free tier available)

### GitHub Models — GPT-4o-mini (`agents.py`)

- **Purpose**: Report generation (Writer) and quality evaluation (Critic)
- **Endpoint**: `https://models.inference.ai.azure.com/chat/completions`
- **Auth**: `Authorization: Bearer $GITHUB_TOKEN`
- **Cost**: Free tier available via GitHub Models

---

## ⚠️ Error Handling

| Scenario | How it's handled |
|----------|-----------------|
| API returns no `choices` | `call_github_model()` returns `"Error: {response}"` instead of crashing |
| No URL found in search results | `run_reader()` returns `"No valid URL found."` |
| Scrape fails (timeout / anti-bot) | `scrape_url()` catches all exceptions and returns a message |
| Critic score can't be parsed | `should_retry()` catches `Exception` and routes to `END` |
| Missing API keys at runtime | Requests will fail with a clear HTTP error |

---

## 📈 Performance Tips

| Goal | Adjustment |
|------|------------|
| **Faster** | Reduce `max_results` to 3, lower threshold to 6, reduce max retries to 1 |
| **Higher Quality** | Increase `max_results` to 10, raise threshold to 8, increase retries to 3 |
| **Lower Cost** | Reduce scrape limit from 3 000 to 2 000, lower retries |

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| `ImportError` for LangChain modules | `pip install --upgrade langchain langchain-core langgraph` |
| `GITHUB_TOKEN` / `TAVILY_API_KEY` not found | Ensure `.env` file exists in the project root with both keys set |
| `"Could not scrape URL"` | Target site may block automated requests — system handles gracefully |
| Streamlit won't open | Check port 8501 is free; try `streamlit run app.py --server.port 8502` |
| Slow response times | Check internet connection; APIs may be rate-limited |

---

## 🔐 Security Best Practices

1. **Never commit `.env`** — it is listed in `.gitignore`
2. **Use minimal-scope tokens** — don't use admin/PAT tokens with broad permissions
3. **Rotate API keys regularly**
4. **Monitor usage** on the GitHub and Tavily dashboards

---

## 🚀 Future Enhancements

- [ ] Multi-language support
- [ ] Save reports to a database
- [ ] Export to PDF / DOCX
- [ ] Custom report templates
- [ ] Historical report tracking
- [ ] Batch research requests
- [ ] Report comparison tool
- [ ] Advanced analytics dashboard

---

## 📄 License

MIT License — see `LICENSE` file for details.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

**Built with ❤️ using LangGraph · LangChain · Streamlit**
