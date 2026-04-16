import requests
import os
from dotenv import load_dotenv
from tools import web_search, scrape_url

load_dotenv()

# ── GitHub Model Call ──
def call_github_model(prompt):
    url = "https://models.inference.ai.azure.com/chat/completions"

    headers = {
        "Authorization": f"Bearer {os.getenv('GITHUB_TOKEN')}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}]
    }

    response = requests.post(url, headers=headers, json=data)
    res = response.json()

    if "choices" not in res:
        return f"Error: {res}"

    return res["choices"][0]["message"]["content"]


# ── SEARCH ──
def run_search(topic: str):
    return web_search.invoke(topic)


# ── READER ──
def run_reader(search_text: str):
    for line in search_text.split("\n"):
        if line.startswith("URL:"):
            url = line.replace("URL:", "").strip()
            return scrape_url.invoke(url)

    return "No valid URL found."


# ── WRITER ──
def writer_chain_fn(topic, research):
    prompt = f"""
You are an expert research writer.

Write a detailed research report.

Topic: {topic}

Research:
{research}

Structure:
- Introduction
- Key Findings
- Conclusion
- Sources
"""
    return call_github_model(prompt)


# ── CRITIC ──
def critic_chain_fn(report):
    prompt = f"""
You are a strict research critic.

Evaluate this report:

{report}

Format:
Score: X/10

Strengths:
- ...

Weaknesses:
- ...

Verdict:
...
"""
    return call_github_model(prompt)