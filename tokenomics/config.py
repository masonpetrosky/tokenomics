"""Paths and display settings shared by the reports and explorer."""

from pathlib import Path

# Installed code reads mutable data and report assets from the working checkout.
_SOURCE = Path(__file__).resolve().parents[1]
ROOT = _SOURCE if (_SOURCE / "run_all.py").is_file() else Path.cwd()
DATA_DIR = ROOT / "data"
DEFAULT_TIER = 100
SLIDER_MIN = 1
SLIDER_MAX = 80
SLIDER_STEP = 0.1
# Comparison tiers can contain plans with different actual monthly fees.
PLAN_FEES = {("Muse", 20): 15, ("Muse", 100): 50}
API_ONLY = {("Claude Fable 5.2", 20)}
ASTRA_RULE = "GPT-6.3 Astra"
ASTRA_PARENT = "GPT-6.2 Astra"
ASTRA_SCALE = 3
ALLOWANCE_SOURCES = {
    "Claude Opus": "Transferred from Opus 5.5",
    "Claude Sonnet": "Transferred from Sonnet 5.5",
    "Muse Ember": "Transferred from Muse Wonder",
    "Gemini Helium": "Transferred from Gemini 4 Neon",
    "GPT-6.1 Terra": "Transferred from Sol",
}
PLAN_NOTES = {
    20: "Muse High costs $15 per month. Claude Pro excludes Fable 5.2, so its default is API pricing.",
    100: "Muse Power costs $50 per month.",
}
PLAN_SUBTITLES = {
    20: "Claude Pro / AI Pro / Plus / Muse High $15",
    100: "Claude Max / Ultra 5x / Pro 100 / Muse Power $50",
    200: "Claude Ultra / Ultra 20x / Pro 200 / Muse Maximum $200",
}
TIERS = tuple(PLAN_SUBTITLES)
# Providers with subscription multiples and their own color. All others are grouped as Other.
PROVIDER_COLORS = {
    "Anthropic": "#D95F02",
    "Google": "#1B78D0",
    "OpenAI": "#1B9E77",
    "Muse": "#7570B3",
}
GROUP_COLORS = {**PROVIDER_COLORS, "Other": "#64748B"}
