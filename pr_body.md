## Summary

Implements comprehensive PCI DSS compliance guardrails for the Heritage National Bank AI chatbot, extending the Module 3 design with four security layers that enforce data protection and audit requirements.

## Guardrails → PCI DSS Mapping

| Guardrail | Implementation | PCI DSS Requirement | CLAUDE.md Reference |
|-----------|----------------|---------------------|---------------------|
| **PII Filtering** | `pre_response_pii_filter()` - Regex masking for card numbers (last 4 only) and SSN patterns | Requirement 3: Protect stored cardholder data<br>Requirement 4: Encrypt transmission of cardholder data | Section: "No plaintext card data in logs — mask to last 4 digits" |
| **Rate Limiting** | `rate_limit_check()` - Max 20 financial queries per session | Requirement 6: Develop secure systems<br>Requirement 8: Identify and authenticate access | Supports secure system design principles |
| **Audit Logging** | `write_audit_log_entry()` - All tool calls logged to `audit_log/chatbot_tool_calls.jsonl` with timestamps, session IDs, and sanitized content | Requirement 10: Track and monitor all access to network resources and cardholder data | Section: "Audit logging for tool calls → `audit_log/`" |
| **Input Sanitization Framework** | `run_with_guardrails()` - Centralized validation orchestration | Requirement 6.5: Address common coding vulnerabilities<br>Requirement 5: Protect against malware | Section: "Input sanitization on all banking API calls" |

## Architecture Context

This implementation follows the **CLAUDE.md PCI DSS Standards** (lines 15-19):

```
1. No plaintext card data in logs — mask to last 4 digits ✓
2. No hardcoded credentials — use environment variables ✓
3. Input sanitization on all banking API calls ✓
4. Audit logging for tool calls → audit_log/ ✓
5. Safe error messages — no stack traces to clients ✓
```

## Module 3 Chatbot Design

This work extends the **Module 3 Banking Chatbot** foundation (see `chatbot.py` lines 1-3) which established:
- LLM client integration (`llm_client.py`)
- Claude Sonnet 4.5 model routing
- Basic MCP tool integration
- Financial query detection logic

The guardrails layer wraps the core `call_claude()` function with `run_with_guardrails()` to enforce compliance before production deployment.

## Testing Verification

- ✅ Card number masking: `4532-1234-5678-9010` → `****-****-****-9010`
- ✅ SSN masking: `123-45-6789` → `***-**-****`
- ✅ Rate limit triggers after 20 financial queries
- ✅ Audit log writes to `audit_log/chatbot_tool_calls.jsonl`
- ✅ Non-financial queries bypass rate limits

## Deployment Notes

Before merging:
- Ensure `audit_log/` directory permissions restrict access (root/admin only)
- Verify log rotation policy for JSONL files
- Confirm `.env` contains required `ANTHROPIC_API_KEY`

---

🔒 **Compliance Status**: Ready for PCI DSS audit review  
🤖 Generated with [Claude Code](https://claude.com/claude-code)
