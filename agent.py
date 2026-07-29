"""
Web Research Agent using Langgraph + Tavily.

Searches the web for a given topic, synthesizes findings, and returns a structured research report 

Usage:
    python agent.py
    python agent.py --query "latest advances in quantum computing"
"""

import argparse
import os
from typing import Annotated, TypedDict
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages

load_dotenv()

class ResearchState(TypedDict):
    messages: Annotated[list, add_messages]
    query: str
    search_results: list[dict]
    report: str

def search_web(state: ResearchState) -> ResearchState:
    tool = TavilySearch(max_results=5)
    raw_results = tool.invoke(state['query'])
    if isinstance(raw_results, dict):
        results = raw_results.get("results",[])
    elif isinstance(raw_results, list):
        results = raw_results
    else:
        results = []
    return {"search_results": results}


def sythesize_report(state: ResearchState) -> ResearchState:
    llm = ChatOpenAI(model='gpt-4o-mini', temperature=0)

    results_text = "\n\n".join(
        f"Source: {r.get('url', 'N/A')}\n Title: {r.get('title','N/A')}\n Content: {r.get('content','')[:500]}"
        for r in state["search_results"]
    )

    messages = [
        SystemMessage(content="You are a research analyst. Synthesize the search results into a clear, structured report with: Summary, Key Findings (bullet points) , and Sources."),
        HumanMessage(content=f"Research Query: {state['query']}\n\n Search results:\n{results_text}"),
    ]

    response = llm.invoke(messages)
    return {"report": response.content, "messages": [response]}

def build_graph() -> StateGraph:
    graph = StateGraph(ResearchState)
    graph.add_node("search", search_web)
    graph.add_node("synthesize", sythesize_report)
    graph.set_entry_point("search")
    graph.add_edge("search", "synthesize")
    graph.add_edge("synthesize", END)
    return graph.compile()

def main():
    parser = argparse.ArgumentParser(description='Web Research Agent')
    parser.add_argument("--query", default="latest advances in AI Agents 2024", help="Research query")
    args = parser.parse_args()

    print(f"\n Researching: {args.query}\n")

    agent = build_graph()

    result = agent.invoke({"query": args.query, "messages": [], "search_results":[], "report": []})

    print("=" * 60)
    print(" Research Report")
    print("=" * 60)
    print(result["report"])

if __name__ == "__main__":
    main()

    