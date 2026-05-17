import streamlit as st


def small_card(title: str, value: str):
    st.markdown(f"**{title}**: {value}")
