import os
import requests
import streamlit as st
import pandas as pd

BACKEND = os.getenv("BACKEND_URL", "http://127.0.0.1:8001/api")

st.set_page_config(page_title="Mimic – Agentic UI", layout="wide")
st.title("Mimic – Streamlit UI (Agentic)")

tab1, tab2, tab3 = st.tabs(["Ask (Agent)", "Install (UI → Agent or Direct)", "Logs & Versions"])

# -------- Helpers
def get_catalog():
    r = requests.get(f"{BACKEND}/catalog/")
    r.raise_for_status()
    return r.json()

def get_logs(app=None):
    params = {"app": app} if app else {}
    r = requests.get(f"{BACKEND}/logs/", params=params)
    r.raise_for_status()
    return r.json()

def invoke_agent(text: str):
    r = requests.post(f"{BACKEND}/agent/", json={"input": text})
    r.raise_for_status()
    return r.json()["output"]

def install_direct(app_name: str, version: str, note: str):
    r = requests.post(f"{BACKEND}/install/", json={
        "app_name": app_name, "version": version, "note": note
    })
    r.raise_for_status()
    return r.json()

# -------- Tab 1: Agent Q&A
with tab1:
    st.subheader("Agent 1: Generic Questions (LLM only)")
    q = st.text_area("Ask anything", height=120)
    if st.button("Ask via Agent"):
        try:
            out = invoke_agent(q)
            st.success(out)
        except Exception as e:
            st.error(f"Error: {e}")

# -------- Tab 2: Install (Simulated)
with tab2:
    st.subheader("Agent 2: Simulated Install")
    try:
        catalog = get_catalog()
        app_names = [c["app_name"] for c in catalog]
        pick = st.selectbox("Application", options=app_names)
        versions = []
        if pick:
            versions = next((c["versions"] for c in catalog if c["app_name"] == pick), [])
        pick_ver = st.selectbox("Version", options=versions)
        note = st.text_input("Optional note", value=f"Install {pick} {pick_ver} on my machine.")
        colA, colB = st.columns(2)
        with colA:
            if st.button("Install via Agent (NL)"):
                text = f"Please install {pick} version {pick_ver}. Note: {note}"
                try:
                    out = invoke_agent(text)
                    st.success(out)
                except Exception as e:
                    st.error(f"Agent error: {e}")
        with colB:
            if st.button("Install directly (API)"):
                try:
                    res = install_direct(pick, pick_ver, note)
                    st.success(res.get("message", "OK"))
                except Exception as e:
                    st.error(f"API error: {e}")
    except Exception as e:
        st.error(f"Catalog error: {e}")

# -------- Tab 3: Logs & Versions
with tab3:
    st.subheader("Agent 3: Logs & Versions")
    try:
        catalog = get_catalog()
        apps_filter = ["(All)"] + [c["app_name"] for c in catalog]
        sel = st.selectbox("Filter by app", options=apps_filter)
        app_filter = None if sel == "(All)" else sel
        logs = get_logs(app_filter)
        st.dataframe(pd.DataFrame(logs), use_container_width=True)

        st.markdown("---")
        st.caption("Available app versions")
        st.dataframe(pd.DataFrame(catalog), use_container_width=True)
    except Exception as e:
        st.error(f"Error loading data: {e}")
