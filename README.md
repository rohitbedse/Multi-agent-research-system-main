# 🧠 Multi-Agent Research System

A sophisticated **AI-powered research agent** that automates the process of researching, analyzing, and generating comprehensive reports. Built with **LangGraph**, **LangChain**, and **Streamlit**.

## 🎯 Overview

The system uses a multi-agent pipeline to:
1. **Search** the web for relevant information
2. **Read** and extract content from URLs
3. **Write** detailed research reports
4. **Critique** the generated reports
5. **Iterate** until quality threshold is met (Score ≥ 7/10)

### Key Features

✅ **Automated Research Pipeline** - End-to-end research workflow  
✅ **Quality Control** - Automatic critique and iteration  
✅ **Web Integration** - Real-time information gathering via Tavily API  
✅ **Smart Scraping** - Extracts clean, relevant content from web pages  
✅ **GitHub Models API** - Uses Azure-hosted GitHub Models (gpt-4o-mini)  
✅ **Retry Logic** - Ensures quality with max 2 retries  
✅ **User-Friendly UI** - Beautiful Streamlit dashboard  

---

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────────────────┐
│         STREAMLIT WEB INTERFACE (app.py)            │
│  ┌───────────────────────────────────────────────┐  │
│  │ User Input: Research Topic                    │  │
│  └─────────────────────┬───────────────────────┘  │
│                        │                          │
├────────────────────────▼──────────────────────────┤
│       LANGGRAPH ORCHESTRATION (graph_pipeline.py) │
│                                                  │
│  ┌─────────────────────────────────────────────┐ │
│  │ SEARCH NODE - Web Search via Tavily API     │ │
│  │ • Agent: run_search() (agents.py)           │ │
│  │ • Retrieves 5 relevant results              │ │
│  │ • Extracts titles, URLs, snippets           │ │
│  └─────────────────────────────────────────────┘ │
│                        │                          │
│  ┌─────────────────────▼─────────────────────┐   │
│  │ READER NODE - URL Content Extraction      │   │
│  │ • Agent: run_reader() (agents.py)         │   │
│  │ • Scrapes best URL from search results    │   │
│  │ • Removes scripts, styles, nav, footer    │   │
│  │ • Returns clean text (max 3000 chars)     │   │
│  └─────────────────────────────────────────────┘ │
│                        │                          │
│  ┌─────────────────────▼─────────────────────┐   │
│  │ WRITER NODE - Report Generation           │   │
│  │ • Agent: writer_chain_fn() (agents.py)    │   │
│  │ • Combines search results + scraped data  │   │
│  │ • Calls GitHub Models API (gpt-4o-mini)  │   │
│  │ • Direct HTTP POST to Azure endpoint       │   │
│  │ • Generates structured report             │   │
│  └─────────────────────────────────────────────┘ │
│                        │                          │
│  ┌─────────────────────▼─────────────────────┐   │
│  │ CRITIC NODE - Quality Evaluation          │   │
│  │ • Agent: critic_chain_fn() (agents.py)    │   │
│  │ • Evaluates report quality                │   │
│  │ • Calls GitHub Models API (gpt-4o-mini)  │   │
│  │ • Assigns score 0-10                      │   │
│  │ • Provides strengths/weaknesses feedback  │   │
│  └─────────────────────────────────────────────┘ │
│                        │                          │
│  ┌─────────────────────▼─────────────────────┐   │
│  │ CONDITIONAL ROUTER - Retry Logic          │   │
│  │ • If Score < 7 & Retry < 2: RETRY         │   │
│  │ • Else: END PIPELINE                      │   │
│  └─────────────────────────────────────────────┘ │
│                                                  │
└─────────────────────────────────────────────────┘
                        │
        ┌───────────────▼────────────────┐
        │  FINAL OUTPUT (Streamlit UI)   │
        │  • Final Report                │
        │  • Critic Feedback             │
        │  • Retry Attempt Counter       │
        └────────────────────────────────┘
```

### File Structure

```
Multi-agent-research-system/
│
├── app.py                    # Streamlit UI entry point
├── agents.py                 # Agent functions (search, read, write, critique)
├── graph_pipeline.py         # LangGraph workflow orchestration
├── tools.py                  # Web search & URL scraping tools
├── requirements.txt          # Python dependencies
├── .env                       # API keys (GITHUB_TOKEN, TAVILY_API_KEY)
└── README.md                 # This file
```

---

## 🔄 Data Flow

```
User Input (Topic)
    ↓
[SEARCH NODE]
    ├─ Query: "Find recent and reliable info about: {topic}"
    ├─ API: Tavily Search API
    └─ Output: 5 results with titles, URLs, snippets
    ↓
[READER NODE]
    ├─ Extract best URL from search results
    ├─ Scrape content using BeautifulSoup
    ├─ Clean HTML (remove scripts, styles, nav, footer)
    └─ Output: Clean text content (max 3000 chars)
    ↓
[WRITER NODE]
    ├─ Input: Topic + Search results + Scraped content
    ├─ API: GitHub Models gpt-4o-mini
    ├─ Generate: Structured research report with:
    │   - Introduction
    │   - Key Findings
    │   - Conclusion
    │   - Sources
    └─ Output: Detailed research report
    ↓
[CRITIC NODE]
    ├─ Input: Generated report
    ├─ API: GitHub Models gpt-4o-mini
    ├─ Evaluate: Quality score (0-10)
    └─ Output: Score + Strengths + Weaknesses + Verdict
    ↓
[DECISION: Score < 7 & Retries < 2?]
    ├─ YES → Increment retry counter → Back to WRITER NODE
    └─ NO → END PIPELINE
    ↓
Final Output to Streamlit UI
    ├─ Final Report
    ├─ Critic Feedback
    └─ Retry Count
```

---

## 🚀 Setup & Installation

### Prerequisites

- Python 3.9+
- GitHub Account (for GitHub Models API access)
- Tavily API Key

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/Multi-agent-research-system.git
cd Multi-agent-research-system
```

### 2. Create Virtual Environment

```bash
python -m venv myenv

# Windows
myenv\Scripts\activate

# macOS/Linux
source myenv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

Create a `.env` file in the project root:

```env
# GitHub Models API (Azure endpoint)
GITHUB_TOKEN=your_github_token_here

# Tavily Search API
TAVILY_API_KEY=your_tavily_api_key_here
```

**How to get API keys:**

- **GitHub Token**: [Create personal access token](https://github.com/settings/tokens)
  - Go to Settings → Developer settings → Personal access tokens
  - Create token with `repo` scope
  - Make sure GitHub Models API is enabled

- **Tavily API**: [Get API key from Tavily](https://tavily.com)
  - Sign up for free account
  - Copy your API key from dashboard

### 5. Run the Application

```bash
streamlit run app.py
```

The app will open at: `http://localhost:8501`

---

## 📖 Usage

### Basic Usage

1. **Enter a Research Topic**
   - Example: "AI in Healthcare", "Quantum Computing", "Blockchain Applications"

2. **Click "Generate Report"**
   - The system will run through the entire pipeline

3. **View Results**
   - **Final Report**: AI-generated comprehensive research
   - **Critic Feedback**: Quality assessment with score

### Example Workflow

**Input**: "Latest advances in CRISPR gene therapy"

**Process**:
1. Search: Finds 5 recent articles about CRISPR
2. Read: Extracts content from top result
3. Write: Generates comprehensive report (1st attempt)
4. Critic: Scores report (e.g., 5/10)
5. Iterate: Since 5 < 7, retry with improved prompt
6. Write: Generates improved report (2nd attempt)
7. Critic: Scores report (e.g., 8/10)
8. End: Score ≥ 7, pipeline completes

**Output**: Final high-quality report with source attribution

---

## 🔧 Configuration

### Modify Retry Behavior

Edit `graph_pipeline.py`:

```python
def should_retry(state: ResearchState):
    retry_count = state.get("retry_count", 0)
    
    if retry_count >= 2:  # ← Change max retries here
        return "end"
    
    # ... rest of code
```

### Change Quality Threshold

Edit `graph_pipeline.py`:

```python
if score < 7:  # ← Change score threshold here
    return "retry"
```

### Adjust Search Results Count

Edit `tools.py`:

```python
results = tavily.search(query=query, max_results=5)  # ← Change here
```

### Modify Report Structure

Edit `agents.py`, in `writer_chain_fn()`:

```python
Structure:
- Introduction
- Key Findings
- Conclusion
- Sources
# ← Add more sections as needed
```

---

## 📊 State Management

The system uses a **TypedDict-based state** for tracking:

```python
class ResearchState(TypedDict, total=False):
    topic: str           # Original research topic
    search: str          # Search results from Tavily
    reader: str          # Scraped content from URL
    writer: str          # Generated research report
    critic: str          # Critic feedback with score
    retry_count: int     # Number of retry attempts
```

---

## 🛠️ API Integrations

### 1. Tavily Search API
- **Purpose**: Web search for current information
- **Rate Limit**: Depends on plan (free tier available)
- **Response**: Top 5 results with titles, URLs, snippets

### 2. GitHub Models (gpt-4o-mini)
- **Purpose**: Report generation and critique
- **Model**: gpt-4o-mini (fast, affordable)
- **Endpoint**: Azure-hosted via `models.inference.ai.azure.com`
- **Cost**: Free tier available

---

## ⚠️ Error Handling

The system includes robust error handling:

- **Missing API Keys**: Validates at startup
- **Network Errors**: Catches request timeouts (8 sec limit on scraping)
- **Parse Errors**: Gracefully handles malformed HTML
- **API Failures**: Returns error messages instead of crashing
- **Score Parsing**: Handles critic response format variations

---

## 📈 Performance Tips

1. **Faster Results**
   - Reduce `max_results` in `tools.py` from 5 to 3
   - Lower quality threshold from 7 to 6
   - Reduce max retries from 2 to 1

2. **Better Quality**
   - Increase `max_results` from 5 to 10
   - Raise quality threshold from 7 to 8
   - Increase max retries from 2 to 3

3. **Cost Optimization**
   - Use GitHub Models (cheaper than OpenAI)
   - Cache results in session state (already done in Streamlit)
   - Reduce scrape character limit from 3000 to 2000

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| `ImportError: cannot import 'create_tool_calling_agent'` | Update langchain: `pip install --upgrade langchain langchain-core` |
| `GITHUB_TOKEN not found` | Check `.env` file exists and `GITHUB_TOKEN` is set |
| `TAVILY_API_KEY not found` | Check `.env` file exists and `TAVILY_API_KEY` is set |
| "Could not scrape URL" | Website may have anti-scraping measures; system handles gracefully |
| Streamlit not opening | Ensure port 8501 is free; try `streamlit run app.py --server.port 8502` |
| Slow response times | Check internet connection; APIs may be rate-limited |

---

## 📝 Example Reports

### Topic: "Artificial Intelligence in Healthcare"

**Generated Report Structure**:
```
INTRODUCTION
- Overview of AI adoption in healthcare
- Current state of technology

KEY FINDINGS
- Diagnostic AI accuracy rates
- Patient outcome improvements
- Cost reduction statistics
- Regulatory challenges

CONCLUSION
- Future prospects
- Recommended next steps

SOURCES
- [Link to source 1]
- [Link to source 2]
- ...
```

**Critic Feedback**:
```
Score: 8/10

Strengths:
✓ Well-researched with current data
✓ Clear structure and flow
✓ Balanced perspective

Weaknesses:
✗ Could include more case studies
✗ Limited discussion on ethics

Verdict: High-quality report ready for publication
```

---

## 🔐 Security Best Practices

1. **Never commit `.env` file** - Add to `.gitignore`
2. **Use token with minimal permissions** - Don't use admin tokens
3. **Rotate API keys regularly** - Change keys periodically
4. **Monitor API usage** - Check GitHub/Tavily dashboards
5. **Validate user input** - Already implemented in Streamlit

---

## 🚀 Future Enhancements

- [ ] Multi-language support
- [ ] Save reports to database
- [ ] Export to PDF/DOCX
- [ ] Custom report templates
- [ ] Historical report tracking
- [ ] Batch research requests
- [ ] Report comparison tool
- [ ] Team collaboration features
- [ ] Webhook integrations
- [ ] Advanced analytics dashboard

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 💬 Support

For questions or issues:
- Open an issue on GitHub
- Check existing documentation
- Review error messages carefully

---

## 📞 Contact

- **Project**: Multi-Agent Research System
- **Status**: Active Development
- **Last Updated**: April 2026

---

**Built with ❤️ using LangGraph + LangChain + Streamlit**
