"""
deal_engine.py
--------------
AI-powered deal memo, comparables, and fund fit generation using Groq.
Free tier — no OpenAI credits needed.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Explicitly load the .env file from the project folder
dotenv_path = Path(__file__).resolve().parent / ".env"

print("Dotenv exists:", dotenv_path.exists())
print("Dotenv path:", dotenv_path)

loaded = load_dotenv(dotenv_path=dotenv_path, override=True)

print("Dotenv loaded:", loaded)
print("API Key:", repr(os.getenv("GROQ_API_KEY")))


def _get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")
    print("API Key inside _get_groq_client:", repr(api_key))
    import streamlit as st

    if not api_key:
        return None, "⚠️ GROQ_API_KEY not found. Add it to your .env file."
    try:
        from groq import Groq

        return Groq(api_key=api_key), None
    except ImportError:
        return None, "⚠️ Groq not installed. Run: pip install groq"


def _call_groq(prompt: str, system: str = None, max_tokens: int = 1500) -> str:
    client, error = _get_groq_client()
    if error:
        return error

    if not system:
        system = """You are a senior partner at a top-tier private equity firm with 20 years of deal experience.
You write concise, analytical, and professional investment memos.
Always use markdown ## headers. Be specific with numbers, multiples, and industry terminology.
Frame estimates as informed analysis — never say you lack information."""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            temperature=0.35,
            max_tokens=max_tokens + 3000,
            extra_body={"reasoning_effort": "low"},
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"⚠️ Error: {str(e)}"


def generate_deal_memo(
    company: str,
    sector: str,
    deal_type: str,
    deal_size: str,
    multiples: list,
    deal_context: str,
) -> tuple[str, str]:
    """
    Generate full investment memo and extract verdict.
    Returns (memo_text, verdict)
    """
    multiple_str = " | ".join([f"{m['name']}: {m['range']}" for m in multiples])

    prompt = f"""Generate a private equity investment memo for **{company}**.

DEAL PARAMETERS:
- Sector: {sector}
- Deal Type: {deal_type}
- Estimated Deal Size: {deal_size}
- Sector Valuation Benchmarks: {multiple_str}

DEAL TYPE CONTEXT:
{deal_context}

FORMAT YOUR RESPONSE EXACTLY WITH THESE ## HEADERS:

## Investment Thesis
[3-4 sentences: why this is an interesting PE opportunity, what value creation story exists]

## Company Overview
[4-5 bullet points: what the business does, revenue model, market position, scale]

## Market Opportunity
[3-4 bullet points: TAM, market dynamics, growth drivers, competitive landscape]

## Financial Snapshot
[4-5 bullet points: estimated revenue range, EBITDA margin profile, growth rate, key financial metrics — use sector benchmarks where specific figures unavailable, frame as estimates]

## Value Creation Levers
[4-5 bullet points: specific operational, commercial, and strategic levers to drive returns]

## Key Risks
[4 bullet points: deal risks, operational risks, market risks, exit risks]

## Exit Options & Timeline
[3 bullet points: realistic exit routes (trade sale, secondary buyout, IPO), timeline, expected multiple]

## Deal Verdict
[Start with exactly one of: BUY, WATCH, or PASS — then 2 sentences of rationale]

Be specific, analytical, and professional. Use PE industry terminology throughout."""

    memo = _call_groq(prompt, max_tokens=1600)

    # Extract verdict
    verdict = "WATCH"
    if "## Deal Verdict" in memo:
        verdict_section = memo.split("## Deal Verdict")[-1][:100].upper()
        if "BUY" in verdict_section:
            verdict = "BUY"
        elif "PASS" in verdict_section:
            verdict = "PASS"
        else:
            verdict = "WATCH"

    return memo, verdict


def generate_comparables(
    company: str,
    sector: str,
    deal_type: str,
) -> str:
    """Generate comparable PE transactions."""

    prompt = f"""Generate a comparable transactions analysis for a potential {deal_type} investment in **{company}** ({sector} sector).

FORMAT YOUR RESPONSE EXACTLY WITH THESE ## HEADERS:

## Comparable Transactions Overview
[2 sentences on the M&A and PE deal landscape for this sector/deal type]

## Deal 1: [Company Name] — [Year]
**Acquirer:** [PE firm or strategic buyer]
**Deal Type:** [LBO / Growth / Strategic acquisition]
**EV/EBITDA Multiple:** [X.Xx]
**Deal Rationale:** [2 sentences on why this is comparable and what drove the valuation]

## Deal 2: [Company Name] — [Year]
**Acquirer:** [PE firm or strategic buyer]
**Deal Type:** [LBO / Growth / Strategic acquisition]
**EV/EBITDA Multiple:** [X.Xx]
**Deal Rationale:** [2 sentences]

## Deal 3: [Company Name] — [Year]
**Acquirer:** [PE firm or strategic buyer]
**Deal Type:** [LBO / Growth / Strategic acquisition]
**EV/EBITDA Multiple:** [X.Xx]
**Deal Rationale:** [2 sentences]

## Deal 4: [Company Name] — [Year]
**Acquirer:** [PE firm or strategic buyer]
**Deal Type:** [LBO / Growth / Strategic acquisition]
**EV/EBITDA Multiple:** [X.Xx]
**Deal Rationale:** [2 sentences]

## Valuation Implications for {company}
[3 bullet points: what the comps suggest about valuation, where {company} sits vs peers, implied valuation range]

Use real, well-known PE transactions where possible. Be specific with multiples and buyers."""

    return _call_groq(prompt, max_tokens=1200)


def generate_fund_fit(
    company: str,
    sector: str,
    deal_type: str,
    fund_description: str,
) -> str:
    """Assess whether the deal fits a fund's thesis."""

    prompt = f"""Assess whether **{company}** ({sector}, {deal_type}) is a good fit for the following fund:

FUND DESCRIPTION:
{fund_description}

FORMAT YOUR RESPONSE EXACTLY WITH THESE ## HEADERS:

## Fund Fit Score
[Give a score out of 10 and one sentence summary — e.g. "7/10 — Strong strategic fit with some sizing considerations"]

## Where It Fits Your Thesis
[4-5 bullet points: specific reasons this deal aligns with the fund's stated criteria]

## Where It Doesn't Fit
[3-4 bullet points: honest assessment of misalignments or gaps vs fund criteria]

## Key Questions to Answer Before Proceeding
[4 bullet points: due diligence questions specific to this fund/deal combination]

## Recommendation
[3 sentences: clear recommendation on whether to proceed to DD, pass, or monitor — with specific rationale tied to the fund's thesis]

Be honest and critical. A good fund fit analysis identifies real misalignments, not just positives."""

    return _call_groq(prompt, max_tokens=1000)
