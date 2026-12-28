"""Opt out of third-party telemetry by default.

Mem0, Cognee, Graphiti and the libraries they use can send anonymous usage data to
third-party services. This project turns that off unless you set the variable yourself.
Each variable is only set when it is not already present in the environment, so an
explicit opt-in (for example MEM0_TELEMETRY=True) still wins.

The variables are read when each library is imported, so this module runs from
`frameworks/__init__.py`, before any of them is imported.
"""

import os

# Environment variable -> value that disables the telemetry.
TELEMETRY_OPT_OUTS = {
    # Cognee (usage events to a Cognee-operated endpoint)
    "TELEMETRY_DISABLED": "1",
    # dlt, which Cognee uses for ingestion
    "RUNTIME__DLTHUB_TELEMETRY": "false",
    # Mem0 (PostHog)
    "MEM0_TELEMETRY": "False",
    # Graphiti (PostHog)
    "GRAPHITI_TELEMETRY_ENABLED": "false",
    # Hugging Face Hub and transformers
    "HF_HUB_DISABLE_TELEMETRY": "1",
    # Streamlit (also set in .streamlit/config.toml, which applies before the app starts)
    "STREAMLIT_BROWSER_GATHER_USAGE_STATS": "false",
    # Cross-tool convention (https://consoledonottrack.com)
    "DO_NOT_TRACK": "1",
}


def disable_third_party_telemetry() -> None:
    for name, value in TELEMETRY_OPT_OUTS.items():
        os.environ.setdefault(name, value)


disable_third_party_telemetry()
