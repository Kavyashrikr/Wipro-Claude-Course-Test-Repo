# hook test
"""
Module 3 — Banking Chatbot (lab stub)
Extended in Module 6 Project 3 with PCI DSS compliance guardrails.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from llm_client import get_llm_client, resolve_model

load_dotenv()

FINANCIAL_KEYWORDS = frozenset({
    "balance", "transfer", "account", "statement", "loan",
    "credit", "debit", "transaction", "payment",
})

session_query_counts: dict[str, int] = {}
MAX_FINANCIAL_QUERIES_PER_SESSION = 20


def is_financial_query(user_message: str) -> bool:
    """Return True if the message looks like a financial query."""
    tokens = set(user_message.lower().split())
    return bool(tokens & FINANCIAL_KEYWORDS)


def call_claude(user_message: str, tools: list[dict[str, Any]] | None = None) -> str:
    """Send a user message to Claude and return the text response."""
    client = get_llm_client()
    response = client.messages.create(
        model=resolve_model("claude-sonnet-4-5"),
        max_tokens=1024,
        tools=tools or [],
        messages=[{"role": "user", "content": user_message}],
    )
    for block in response.content:
        if block.type == "text":
            return block.text
    return ""


def pre_response_pii_filter(response: str) -> str:
    """Mask PII in response text per PCI DSS requirements."""
    filtered = response
    filtered = re.sub(
        r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b',
        lambda m: '****-****-****-' + m.group()[-4:],
        filtered
    )
    filtered = re.sub(
        r'\b\d{3}-\d{2}-\d{4}\b',
        '***-**-****',
        filtered
    )
    return filtered


def rate_limit_check(session_id: str, user_message: str) -> None:
    """Enforce max 20 financial queries per session. Raises ValueError if exceeded."""
    if not is_financial_query(user_message):
        return

    current_count = session_query_counts.get(session_id, 0)
    if current_count >= MAX_FINANCIAL_QUERIES_PER_SESSION:
        raise ValueError(
            f"Rate limit exceeded: maximum {MAX_FINANCIAL_QUERIES_PER_SESSION} "
            "financial queries per session"
        )
    session_query_counts[session_id] = current_count + 1


def write_audit_log_entry(
    session_id: str,
    user_message: str,
    response: str,
    tool_calls: list[dict[str, Any]] | None = None,
) -> None:
    """Write audit log entry to audit_log/chatbot_tool_calls.jsonl."""
    audit_dir = Path("audit_log")
    audit_dir.mkdir(exist_ok=True)

    log_entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "session_id": session_id,
        "user_message": user_message[:100],
        "response_preview": pre_response_pii_filter(response[:100]),
        "is_financial": is_financial_query(user_message),
        "tool_calls": tool_calls or [],
    }

    log_file = audit_dir / "chatbot_tool_calls.jsonl"
    with open(log_file, "a") as f:
        f.write(json.dumps(log_entry) + "\n")


def run_with_guardrails(
    session_id: str,
    user_message: str,
    tools: list[dict[str, Any]] | None = None,
) -> str:
    """Execute chatbot with full PCI DSS compliance guardrails."""
    rate_limit_check(session_id, user_message)

    raw_response = call_claude(user_message, tools)

    filtered_response = pre_response_pii_filter(raw_response)

    write_audit_log_entry(session_id, user_message, filtered_response)

    return filtered_response


def handle_message(user_message: str) -> str:
    """Basic chatbot handler — guardrails added in Module 6 Project 3."""
    return call_claude(user_message)


if __name__ == "__main__":
    print(handle_message("What services does Heritage National Bank offer?"))
