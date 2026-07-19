"""
sectors.py
----------
PE sector configurations, valuation multiples, and deal type contexts.
"""

SECTORS = {
    "Technology": {
        "icon": "💻",
        "color": "#6366f1",
        "description": "SaaS, fintech, enterprise software & platforms",
    },
    "Healthcare": {
        "icon": "🏥",
        "color": "#10b981",
        "description": "MedTech, healthcare services, pharma & diagnostics",
    },
    "Business Services": {
        "icon": "🏢",
        "color": "#f59e0b",
        "description": "Outsourcing, consulting, staffing & professional services",
    },
    "Consumer & Retail": {
        "icon": "🛒",
        "color": "#ec4899",
        "description": "D2C brands, retail chains, e-commerce & leisure",
    },
    "Financial Services": {
        "icon": "🏦",
        "color": "#3b82f6",
        "description": "InsurTech, payments, lending & wealth management",
    },
    "Industrials": {
        "icon": "⚙️",
        "color": "#f97316",
        "description": "Manufacturing, logistics, engineering & infrastructure",
    },
}


def get_sector_multiples(sector: str) -> list:
    multiples = {
        "Technology": [
            {"name": "EV / Revenue", "range": "4x – 12x"},
            {"name": "EV / EBITDA", "range": "18x – 35x"},
            {"name": "EV / ARR", "range": "5x – 15x"},
        ],
        "Healthcare": [
            {"name": "EV / Revenue", "range": "2x – 6x"},
            {"name": "EV / EBITDA", "range": "12x – 22x"},
            {"name": "EV / EBIT", "range": "15x – 25x"},
        ],
        "Business Services": [
            {"name": "EV / Revenue", "range": "1x – 3x"},
            {"name": "EV / EBITDA", "range": "8x – 16x"},
            {"name": "EV / EBIT", "range": "10x – 18x"},
        ],
        "Consumer & Retail": [
            {"name": "EV / Revenue", "range": "0.5x – 3x"},
            {"name": "EV / EBITDA", "range": "6x – 14x"},
            {"name": "EV / EBIT", "range": "8x – 16x"},
        ],
        "Financial Services": [
            {"name": "EV / Revenue", "range": "2x – 8x"},
            {"name": "EV / EBITDA", "range": "10x – 20x"},
            {"name": "Price / Book", "range": "1x – 4x"},
        ],
        "Industrials": [
            {"name": "EV / Revenue", "range": "0.8x – 2.5x"},
            {"name": "EV / EBITDA", "range": "7x – 14x"},
            {"name": "EV / EBIT", "range": "9x – 16x"},
        ],
    }
    return multiples.get(sector, [
        {"name": "EV / Revenue", "range": "1x – 5x"},
        {"name": "EV / EBITDA", "range": "8x – 18x"},
        {"name": "EV / EBIT", "range": "10x – 20x"},
    ])


def get_deal_type_context(deal_type: str) -> str:
    contexts = {
        "Leveraged Buyout (LBO)": """
        LBO transactions typically target mature businesses with stable, predictable cash flows
        capable of servicing significant debt loads (typically 4-6x EBITDA leverage). Key value
        creation levers include operational improvement, margin expansion, bolt-on acquisitions,
        and multiple arbitrage at exit. Hold period typically 4-6 years with exit via trade sale,
        secondary buyout, or IPO.
        """,
        "Growth Equity": """
        Growth equity investments target high-growth businesses that are past early-stage risk
        but require capital to scale. Typically minority stakes with limited or no leverage.
        Value creation driven by revenue growth, market expansion, and product development.
        Investors seek businesses with proven unit economics, strong management, and clear
        paths to profitability. Hold period typically 3-5 years.
        """,
        "Venture Capital": """
        Venture investments target early-stage businesses with high growth potential and
        significant market opportunity. High risk, high return profile with portfolio approach.
        Key considerations include team quality, market size (TAM), product differentiation,
        and path to scale. Most investments will fail; returns driven by outlier performers.
        """,
        "Distressed / Turnaround": """
        Distressed investments target companies facing financial or operational difficulties,
        often available at significant discounts to intrinsic value. Requires operational
        expertise to execute turnaround. Key considerations include liquidity runway, debt
        structure, management capability, and speed of stabilisation. Higher risk but
        potential for outsized returns if turnaround succeeds.
        """,
        "Buy & Build Platform": """
        Buy and build strategies involve acquiring a platform business and growing through
        bolt-on acquisitions to create scale and market leadership. Value created through
        multiple arbitrage (buying small at low multiples, selling large at higher multiples),
        synergy realisation, and operational standardisation. Requires strong M&A capability
        and integration expertise.
        """,
    }
    return contexts.get(deal_type, "")
