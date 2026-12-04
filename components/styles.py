import streamlit as st


def inject_custom_css() -> None:
    """Apply clean modern visual tokens, cards, and responsive mobile stacking."""
    st.markdown(
        """
        <style>
        /* Design Tokens */
        :root {
            --bg-page: #F5F7FB;
            --bg-surface: #FFFFFF;
            --accent-primary: #315EAA;
            --text-heading: #17243A;
            --text-secondary: #65738A;
            --border-subtle: #E2E8F0;
            --status-success: #18865B;
        }

        .stApp {
            background-color: var(--bg-page);
            color: var(--text-heading);
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }

        /* Header Banner Card */
        .studio-header {
            background-color: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 1.25rem 1.5rem;
            margin-bottom: 1rem;
            box-shadow: 0 1px 3px rgba(23, 36, 58, 0.04);
        }
        .studio-title {
            color: var(--text-heading);
            font-size: 1.75rem;
            font-weight: 700;
            margin: 0;
            letter-spacing: -0.02em;
        }
        .studio-subtitle {
            color: var(--text-secondary);
            font-size: 0.95rem;
            margin: 0.25rem 0 0 0;
        }

        /* Metric Cards */
        div[data-testid="stMetric"] {
            background-color: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            padding: 0.85rem 1rem;
            box-shadow: 0 1px 2px rgba(23, 36, 58, 0.03);
        }
        div[data-testid="stMetric"] label {
            color: var(--text-secondary) !important;
            font-size: 0.82rem !important;
        }
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
            color: var(--text-heading) !important;
            font-size: 1.15rem !important;
            font-weight: 600 !important;
        }

        /* Image Preview Containers */
        div[data-testid="stImage"] img {
            border-radius: 12px;
            border: 1px solid var(--border-subtle);
        }

        /* Primary Action Button */
        button[kind="primary"] {
            background-color: var(--accent-primary) !important;
            border-color: var(--accent-primary) !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
        }
        button[kind="secondary"] {
            border-radius: 10px !important;
            border-color: var(--border-subtle) !important;
        }

        /* Footer */
        .studio-footer {
            text-align: center;
            color: var(--text-secondary);
            font-size: 0.82rem;
            padding: 1.25rem 0 0.5rem 0;
            border-top: 1px solid var(--border-subtle);
            margin-top: 2rem;
        }

        /* Mobile Responsive Stacking */
        @media (max-width: 768px) {
            div[data-testid="stHorizontalBlock"] {
                flex-direction: column !important;
            }
            div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {
                width: 100% !important;
                flex: 1 1 100% !important;
            }
            .studio-title {
                font-size: 1.4rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )