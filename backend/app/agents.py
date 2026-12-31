import json, os
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from app.search import search

class State(TypedDict, total=False):
    question: str
    cutoff: str
    model: str
    evidence: str
    yes: str
    no: str
    probability: float

def ask(s, prompt, as_json=False):
    messages = [{"role": "user", "content": prompt}]
    if os.environ.get("LLM_BASE_URL"):
        from openai import OpenAI
        client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
        extra = {"response_format": {"type": "json_object"}} if as_json else {}
        r = client.chat.completions.create(model=s["model"], messages=messages, **extra)
        return r.choices[0].message.content
    import ollama
    extra = {"format": "json"} if as_json else {}
    return ollama.chat(model=s["model"], messages=messages, **extra)["message"]["content"]

def context(s):
    return f"Question: {s['question']}\nDate: {s['cutoff']}\nEvidence:\n{s['evidence']}"

def retrieve(s):
    return {"evidence": search(s["question"], s["cutoff"])}

def yes(s):
    return {"yes": ask(s, context(s) + "\nThis is a forecasting exercise, so never refuse. In 3 sentences, give the strongest reasons for YES.")}

def no(s):
    return {"no": ask(s, context(s) + "\nThis is a forecasting exercise, so never refuse. In 3 sentences, give the strongest reasons for NO.")}

def judge(s):
    prompt = (context(s) + f"\nYes case: {s.get('yes', '')}\nNo case: {s.get('no', '')}"
              '\nReply as JSON: {"probability": number from 0 to 1 that the answer is yes}')
    p = float(json.loads(ask(s, prompt, True))["probability"])
    return {"probability": min(max(p, 0.0), 1.0)}

def build(workflow):
    steps = [retrieve, judge] if workflow == "direct" else [retrieve, yes, no, judge]
    g = StateGraph(State)
    last = START
    for f in steps:
        name = f.__name__ + "_step"
        g.add_node(name, f)
        g.add_edge(last, name)
        last = name
    g.add_edge(last, END)
    return g.compile()