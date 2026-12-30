"""Design tokens and custom CSS for the Streamlit frontend."""

import streamlit as st


def inject_custom_css() -> None:
    """Inject consistent PAF-IAST academic/modern CSS styles."""
    st.markdown(
        """
        <style>
            .main-header {
                background: linear-gradient(100deg, #1B365D 0%, #245B84 55%, #2E86AB 100%);
                padding: 1.35rem 1.6rem;
                border-radius: 12px;
                color: #FFFFFF;
                margin-bottom: 1.25rem;
                box-shadow: 0 4px 14px rgba(27, 54, 93, 0.14);
            }
            .main-header h1 {
                margin: 0;
                font-size: 1.72rem;
                color: #FFFFFF;
                letter-spacing: -0.01em;
            }
            .main-header p {
                margin: 0.35rem 0 0 0;
                font-size: 0.94rem;
                color: #E2EEF8;
            }
            .skill-badge {
                display: inline-block;
                padding: 0.3rem 0.72rem;
                margin: 0.22rem 0.28rem 0.22rem 0;
                border-radius: 999px;
                font-size: 0.84rem;
                font-weight: 600;
            }
            .badge-matched {
                background-color: #E3F6F3;
                color: #166B60;
                border: 1px solid #2A9D8F;
            }
            .badge-missing {
                background-color: #FDECE8;
                color: #A83A21;
                border: 1px solid #E76F51;
            }
            .badge-under {
                background-color: #FFF8E1;
                color: #8A6200;
                border: 1px solid #E9C46A;
            }
            .badge-extra {
                background-color: #EDF2F7;
                color: #2D3748;
                border: 1px solid #CBD5E0;
            }
            .formula-box {
                background-color: #F4F7FA;
                border-left: 4px solid #1B365D;
                padding: 0.85rem 1.05rem;
                border-radius: 6px;
                font-size: 0.9rem;
                color: #1E293B;
                margin: 0.6rem 0 1rem 0;
            }
            .section-card {
                background-color: #F8FAFC;
                border: 1px solid #DCE5F0;
                border-radius: 10px;
                padding: 0.9rem 1.1rem;
                margin-bottom: 0.8rem;
                color: #1E293B;
            }
            .disclaimer-box {
                background-color: #FFF9EB;
                border: 1px solid #F0D58C;
                border-radius: 8px;
                padding: 0.8rem 1rem;
                font-size: 0.86rem;
                color: #5C4710;
                margin-top: 1.1rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )
