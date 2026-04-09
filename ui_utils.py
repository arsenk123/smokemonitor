import streamlit as st


def apply_global_style() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 2rem;
            max-width: 1400px;
        }

        .app-hero {
            padding: 1.4rem 1.5rem;
            border-radius: 22px;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 55%, #334155 100%);
            color: white;
            margin-bottom: 1rem;
            box-shadow: 0 10px 30px rgba(15, 23, 42, 0.18);
        }

        .app-hero h1 {
            margin: 0 0 0.35rem 0;
            font-size: 2rem;
            line-height: 1.2;
        }

        .app-hero p {
            margin: 0;
            opacity: 0.92;
            font-size: 1rem;
        }

        .app-badge {
            display: inline-block;
            margin-bottom: 0.7rem;
            padding: 0.28rem 0.7rem;
            border-radius: 999px;
            background: rgba(255,255,255,0.12);
            font-size: 0.82rem;
            font-weight: 600;
        }

        .section-title {
            margin-top: 0.6rem;
            margin-bottom: 0.2rem;
            font-size: 1.25rem;
            font-weight: 700;
        }

        .section-subtitle {
            margin-top: 0;
            margin-bottom: 0.9rem;
            color: #475569;
            font-size: 0.95rem;
        }

        .soft-card {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 18px;
            padding: 1rem 1rem 0.9rem 1rem;
            margin-bottom: 0.8rem;
        }

        .soft-card h4 {
            margin: 0 0 0.3rem 0;
            font-size: 1rem;
        }

        .soft-card p {
            margin: 0;
            color: #475569;
            font-size: 0.93rem;
        }

        .footer-note {
            margin-top: 1.2rem;
            padding-top: 0.8rem;
            border-top: 1px solid #e2e8f0;
            color: #64748b;
            font-size: 0.9rem;
        }

        div[data-testid="stMetric"] {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            padding: 0.8rem;
            border-radius: 18px;
        }

        div[data-testid="stDataFrame"] {
            border-radius: 16px;
            overflow: hidden;
        }

        .stButton > button {
            border-radius: 14px;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str, badge: str | None = None) -> None:
    badge_html = f'<div class="app-badge">{badge}</div>' if badge else ""
    st.markdown(
        f"""
        <div class="app-hero">
            {badge_html}
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, subtitle: str | None = None) -> None:
    subtitle_html = f'<div class="section-subtitle">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="section-title">{title}</div>
        {subtitle_html}
        """,
        unsafe_allow_html=True,
    )


def render_soft_card(title: str, text: str) -> None:
    st.markdown(
        f"""
        <div class="soft-card">
            <h4>{title}</h4>
            <p>{text}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer(text: str) -> None:
    st.markdown(f'<div class="footer-note">{text}</div>', unsafe_allow_html=True)