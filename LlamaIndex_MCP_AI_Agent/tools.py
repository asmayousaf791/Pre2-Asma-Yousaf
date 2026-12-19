"""
AI Agent Tools (G:\AI_Agent_Project\tools.py)
Provides two core capabilities to the LlamaIndex FunctionAgent:
  1. Live Web / Google Search (`web_search`) for real-time latest information
  2. Temporary Student Database Tools (`query_students`, `get_student_statistics`,
     `update_student_status`, `add_new_student`)
"""

import json
from typing import Dict, List

import requests
from ddgs import DDGS

from student_db import (
    add_student_db,
    get_db_summary,
    search_students_db,
    update_status_db,
)


# Live trace log reset before every user question so CLI & Web UI show exact tool calls
LAST_TOOL_CALLS: List[Dict] = []


def clear_tool_trace() -> None:
    LAST_TOOL_CALLS.clear()


def _record(tool_name: str, args: Dict, preview: str) -> None:
    entry = {"tool": tool_name, "args": args, "preview": preview}
    LAST_TOOL_CALLS.append(entry)
    print(f"  [TOOL CALLED] {tool_name}({args}) -> {preview}")


def web_search(query: str, max_results: int = 5) -> str:
    """
    Search the live internet (Google / DuckDuckGo Web Search) to retrieve the latest,
    up-to-date real-world information, current news, prices, sports scores, or technology updates.
    Use this tool whenever the user asks for recent, live, or external real-world facts.
    """
    try:
        results = list(DDGS().text(query, max_results=int(max_results)))
        if not results:
            _record("web_search", {"query": query}, "0 results")
            return "No live web search results found for this query."
        formatted = []
        for i, r in enumerate(results, 1):
            formatted.append(
                f"{i}. {r.get('title', 'No Title')}\n"
                f"   Snippet: {r.get('body', '')}\n"
                f"   URL: {r.get('href', '')}"
            )
        output = "\n\n".join(formatted)
        _record("web_search", {"query": query}, f"{len(results)} live web results")
        return output
    except Exception as exc:
        err = f"Web search error: {exc}"
        _record("web_search", {"query": query}, err)
        return err


_TICKER_MAP = {
    "apple": "AAPL",
    "nvidia": "NVDA",
    "tesla": "TSLA",
    "microsoft": "MSFT",
    "google": "GOOGL",
    "alphabet": "GOOGL",
    "amazon": "AMZN",
    "meta": "META",
    "facebook": "META",
    "netflix": "NFLX",
    "bitcoin": "BTC-USD",
    "btc": "BTC-USD",
    "ethereum": "ETH-USD",
    "eth": "ETH-USD",
}


def get_stock_price(symbol_or_company: str) -> str:
    """
    Fetch the exact live real-time stock or crypto market price (in USD) using Yahoo Finance.
    Accepts either a ticker symbol (e.g., 'AAPL', 'NVDA', 'TSLA', 'BTC-USD') or a company name
    (e.g., 'Apple', 'Nvidia', 'Tesla', 'Google', 'Microsoft', 'Bitcoin').
    ALWAYS use this tool whenever the user asks for an exact stock price or crypto price.
    """
    raw = (symbol_or_company or "").strip()
    ticker = _TICKER_MAP.get(raw.lower(), raw.upper())
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?interval=1d&range=1d"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        r.raise_for_status()
        meta = r.json()["chart"]["result"][0]["meta"]
        price = meta.get("regularMarketPrice")
        prev = meta.get("chartPreviousClose")
        currency = meta.get("currency", "USD")
        exch = meta.get("exchangeName", "")
        change = round(price - prev, 2) if (price is not None and prev is not None) else None
        pct = round((change / prev) * 100, 2) if (change is not None and prev) else None
        payload = {
            "ticker": ticker,
            "exchange": exch,
            "live_price": price,
            "currency": currency,
            "previous_close": prev,
            "change": change,
            "change_percent": pct,
        }
        _record("get_stock_price", {"ticker": ticker}, f"{price} {currency}")
        return json.dumps(payload, indent=2)
    except Exception as exc:
        err = f"Could not fetch live price for '{ticker}': {exc}"
        _record("get_stock_price", {"ticker": ticker}, err)
        return err


def query_students(
    name: str = "",
    department: str = "",
    status: str = "",
    min_gpa: float = 0.0,
) -> str:
    """
    Search and filter records in the temporary Student Database by student name,
    department (e.g., Artificial Intelligence, Computer Science, Data Science,
    Software Engineering, Electrical Engineering — abbreviations like AI, CS, DS work too),
    status (Active, Graduated, On-Leave, Probation), or minimum GPA.
    Use this tool for any question about students, their departments, statuses, or GPAs.
    """
    rows = search_students_db(name=name, department=department, status=status, min_gpa=min_gpa)
    _record(
        "query_students",
        {"name": name, "department": department, "status": status, "min_gpa": min_gpa},
        f"{len(rows)} matching student(s)",
    )
    if not rows:
        return "No students matched those filter criteria in the Student Database."
    return json.dumps(rows, indent=2)


def get_student_statistics() -> str:
    """
    Get overall summary statistics from the temporary Student Database, including total
    student count, average GPA, breakdown by department, and breakdown by status
    (Active, Graduated, On-Leave, Probation).
    """
    stats = get_db_summary()
    _record("get_student_statistics", {}, f"total={stats['total_students']}, avg_gpa={stats['average_gpa']}")
    return json.dumps(stats, indent=2)


def update_student_status(student_name: str, new_status: str) -> str:
    """
    Update the enrollment status of an existing student in the temporary Student Database
    (e.g., change status to 'Active', 'Graduated', 'On-Leave', or 'Probation').
    """
    updated = update_status_db(student_name=student_name, new_status=new_status)
    if not updated:
        _record("update_student_status", {"student_name": student_name, "new_status": new_status}, "Not found")
        return f"Student '{student_name}' was not found in the Student Database."
    _record(
        "update_student_status",
        {"student_name": updated["name"], "new_status": updated["status"]},
        f"Updated {updated['student_id']}",
    )
    return json.dumps({"message": "Student status updated successfully.", "student": updated}, indent=2)


def add_new_student(
    name: str,
    department: str,
    status: str = "Active",
    semester: int = 1,
    gpa: float = 3.5,
) -> str:
    """
    Add a brand-new student record into the temporary Student Database with their name,
    department, enrollment status, semester number, and GPA.
    """
    created = add_student_db(
        name=name, department=department, status=status, semester=semester, gpa=gpa
    )
    _record("add_new_student", {"name": name, "department": department}, f"Added {created['student_id']}")
    return json.dumps({"message": "New student added successfully.", "student": created}, indent=2)
