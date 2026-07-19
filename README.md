---
title: PE Deal Scanner
emoji: 🔍
colorFrom: purple
colorTo: blue
sdk: docker
app_port: 8501
pinned: false
---

# PE Deal Scanner

AI-powered private equity deal assessment tool. Generate investment memos, comparable transactions, and fund fit analysis for any company across 6 sectors.

## Features
- 📋 Full Investment Memo (thesis, financials, risks, exit options, verdict)
- 🔄 Comparable Deals (real PE transactions with multiples)
- 🎯 Fund Fit Analysis (assess deal vs your fund's thesis)
- ⬇️ Download deal memos as Markdown

## Sectors
- 💻 Technology
- 🏥 Healthcare
- 🏢 Business Services
- 🛒 Consumer & Retail
- 🏦 Financial Services
- ⚙️ Industrials

## Deal Types
- Leveraged Buyout (LBO)
- Growth Equity
- Venture Capital
- Distressed / Turnaround
- Buy & Build Platform

## Setup
Add `GROQ_API_KEY` to Space secrets, then run `streamlit run app.py`

## Tech Stack
Python · Streamlit · Groq (free) · Zero database
