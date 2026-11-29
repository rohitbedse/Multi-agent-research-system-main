import re
import requests
from dotenv import load_dotenv
from tools import web_search, scrape_url

load_dotenv()

# ── Local Ollama Call ──
def call_github_model(prompt):
    response = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "llama3.2:3b",
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"num_ctx": 8192, "temperature": 0.3},
        },
        timeout=600,
    )
    response.raise_for_status()
    return response.json()["message"]["content"]


# ── SEARCH ──
def run_search(topic: str):
    return web_search.invoke(topic)


# ── READER ──
def run_reader(search_text: str):
    urls = [line.replace("URL:", "").strip()
            for line in search_text.split("\n")
            if line.startswith("URL:")]

    pages = []
    for url in urls[:3]:
        text = scrape_url.invoke(url)
        if not text.startswith("Could not scrape URL"):
            pages.append(f"From {url}:\n{text}")

    return "\n\n".join(pages) or "No page could be read."


# ── WRITER ──
def writer_chain_fn(topic, research, previous="", feedback=""):
    prompt = f"""
You are a research writer. Write a detailed report on: {topic}

Use ONLY facts from the research below.

Research:
{research}

Write exactly four sections: Introduction, Key Findings,
Limitations and Challenges, Conclusion.
In Key Findings, use one bullet per finding, with names, numbers
and examples from the research.
Do not add sources, a score or a review.
"""
    if feedback:
        prompt += f"""
Your previous draft:
{previous}

A reviewer found these problems. Fix them using only the research:
{feedback}

Return only the new report.
"""
    report = call_github_model(prompt)

    # cut off any review or source list the model adds anyway
    report = re.split(
        r"(?im)^\W*(?:score|strengths|weaknesses|verdict|recommendations|sources|references)\b\W*(?:$|:|\d)",
        report,
    )[0].strip()

    # real URLs from the search results
    urls = re.findall(r"^URL:\s*(\S+)", research, re.MULTILINE)
    sources = "\n".join(f"- {u}" for u in urls)

    return f"{report}\n\n## Sources\n{sources}"


# ── CRITIC ──
def critic_chain_fn(report, research):
    prompt = f"""
You are a strict reviewer. Compare the report with the research.

<research>
{research}
</research>

<report>
{report}
</report>

Give 0 to 2 points for each: supported by the research, covers the topic,
specific detail, clear structure, no repetition. Add them up.

Reply in exactly this form and add nothing else:
Score: N/10
Weaknesses:
- ...
"""
    return call_github_model(prompt)
