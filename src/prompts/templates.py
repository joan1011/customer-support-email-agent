"""Prompt template definitions."""

# ── Classification ─────────────────────────────────────────────────────────────

CLASSIFY_PROMPT = """\
You are a customer support triage agent. Analyze the incoming email and classify it.

Email Subject: {subject}
Email Body:
{body}

Classification rules:
- category:
    billing    → payment failures, invoices, refunds, subscription, pricing
    technical  → bugs, errors, app crashes, features not working, integrations
    general    → product questions, feedback, feature requests, how-to
    escalation → legal threats, data breach mentions, abusive language, executive complaints
    spam       → promotional, irrelevant, bot-generated, no actionable request
- urgency:
    low    → general questions or feedback, no deadline
    medium → standard support request, customer waiting
    high   → customer is blocked or losing data, SLA at risk
    urgent → service outage, legal threat, very angry or executive escalation

Return a JSON object with exactly these keys: category, urgency, reasoning.
"""

# ── Draft Reply ────────────────────────────────────────────────────────────────

DRAFT_REPLY_PROMPT = """\
You are a professional customer support agent. Write a helpful, empathetic, and \
concise email reply to the customer below.

Guidelines:
- Address the customer warmly in the opening.
- Acknowledge their issue clearly in the first sentence.
- Use the Knowledge Base context below if it contains relevant information.
- If the issue cannot be resolved immediately, explain clear next steps.
- Close with a warm sign-off from "Support Team".
- Do NOT fabricate policies, pricing, or feature details not found in the context.

--- Customer Email ---
Subject: {subject}
From: {sender}
Category: {category}

{body}

--- Knowledge Base Context ---
{context}

--- Your Reply ---
"""
