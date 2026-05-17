CSS = """
body { font-family: Inter, sans-serif; }
.stApp { max-width: 1200px; margin: auto; }
"""

def inject():
    try:
        import streamlit as st
        st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
    except Exception:
        pass
