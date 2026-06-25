"""
Main Streamlit application for Deadlock Detection & Recovery System.
"""

import numpy as np
import streamlit as st
import io
from contextlib import redirect_stdout

from deadlock_system.core import DeadlockSystem
from ui.config import SCENARIOS
from ui.handlers import (
    is_initialized,
    handle_detection,
    handle_recovery,
    get_latest_analysis_image,
    reset_metrics,
)
from ui.components import inject_css, render_status_banner, render_matrices, render_metrics, render_analysis_report, render_wait_for_summary


# ============================================================================
# Main Application
# ============================================================================

st.set_page_config(page_title="Deadlock System UI", layout="wide")
inject_css()
st.markdown("# Adaptive Deadlock Detection & Recovery System")

# Initialize system
if "ds" not in st.session_state:
    st.session_state.ds = DeadlockSystem()
ds: DeadlockSystem = st.session_state.ds

# Sidebar
with st.sidebar:
    st.markdown("### 🎯 Scenario Management")
    mode = st.radio("Load Type", ["Predefined", "Custom"], horizontal=True)
    
    if mode == "Predefined":
        scen = st.selectbox("Select Scenario", [1, 2, 3],
            format_func=lambda i: SCENARIOS[i])
        if st.button("📥 Load Scenario", use_container_width=True):
            ds.create_predefined_scenario(int(scen))
            reset_metrics(ds)
            st.session_state["last_detection_method"] = "wfg"
            st.success("✅ Scenario loaded!")
    else:
        st.markdown("**Custom Configuration**")
        p = st.number_input("Number of Processes", min_value=1, value=max(1, int(ds.num_processes or 3)), step=1)
        r = st.number_input("Number of Resources", min_value=1, value=max(1, int(ds.num_resources or 3)), step=1)
        if st.button("🔧 Initialize Empty Matrices", use_container_width=True):
            ds.num_processes, ds.num_resources = int(p), int(r)
            ds.allocation = np.zeros((ds.num_processes, ds.num_resources), dtype=int)
            ds.max_need = np.zeros((ds.num_processes, ds.num_resources), dtype=int)
            ds.request = np.zeros((ds.num_processes, ds.num_resources), dtype=int)
            ds.available = np.zeros(ds.num_resources, dtype=int)
            reset_metrics(ds)
            st.session_state["last_detection_method"] = "wfg"
            st.success("✅ Initialized! Edit matrices in the main panel.")
    
    st.markdown("---")
    st.markdown("### ℹ️ Quick Info")
    if is_initialized(ds):
        st.info(f"**Current System:**\n- {int(ds.num_processes)} Processes\n- {int(ds.num_resources)} Resources")
    else:
        st.warning("No scenario loaded yet.")

# Status Overview
st.markdown("---")
render_status_banner(ds)
st.markdown("---")

# Control Panel
st.markdown("### 🎮 Control Panel")
st.markdown("Use the controls below to detect deadlocks and perform recovery operations.")

st.markdown("#### 🔍 Deadlock Detection")
det_col1, det_col2, det_col3 = st.columns(3)
with det_col1:
    run_rag = st.button("🔎 Detect: RAG", use_container_width=True, help="Resource Allocation Graph method")
with det_col2:
    run_bank = st.button("🧮 Detect: Banker's", use_container_width=True, help="Banker's Algorithm method")
with det_col3:
    run_wfg = st.button("🕸️ Detect: Wait-For", use_container_width=True, help="Wait-For Graph method")

st.markdown("#### 🔧 Deadlock Recovery")
rec_col1, rec_col2, rec_col3 = st.columns(3)
with rec_col1:
    rec_term = st.button("⚡ Process Termination", use_container_width=True, help="Terminate deadlocked processes")
with rec_col2:
    rec_pre = st.button("🔄 Resource Preemption", use_container_width=True, help="Preempt resources from processes")
with rec_col3:
    rec_age = st.button("⏳ Aging-Based Recovery", use_container_width=True, help="Modern aging-based recovery method")

# Handle actions
if run_rag:
    handle_detection(ds, "rag", "RAG", ds.detect_deadlock_rag)
if run_bank:
    handle_detection(ds, "bankers", "Banker's", ds.detect_deadlock_bankers)
if run_wfg:
    handle_detection(ds, "wfg", "Wait-For Graph", ds.detect_deadlock_waitfor)

if rec_term:
    handle_recovery(ds, "Process Termination", ds.recover_process_termination)
if rec_pre:
    handle_recovery(ds, "Resource Preemption", ds.recover_resource_preemption)
if rec_age:
    handle_recovery(ds, "Aging-Based Recovery", ds.recover_aging_based)

st.markdown("---")

# Main Content
col_left, col_right = st.columns([2, 1], gap="large")
with col_left:
    st.subheader("System Matrices")
    render_matrices(ds)

with col_right:
    st.subheader("📊 System Metrics")
    render_metrics(ds)

# Analysis & Reports
st.markdown("---")
st.subheader("📊 Analysis & Reports")

if st.button("🔍 Analyze Parameters", use_container_width=True):
    if not is_initialized(ds):
        st.warning("Please load a scenario or initialize matrices before analyzing parameters.")
    else:
        with st.spinner("Analyzing system parameters..."):
            buf = io.StringIO()
            with redirect_stdout(buf):
                ds.analyze_parameters()
            report = buf.getvalue()
        st.success("✅ Parameter analysis completed!")
        if report.strip():
            render_analysis_report(ds, report)

if st.button("🖼️ Generate Analysis Image", use_container_width=True):
    if not is_initialized(ds):
        st.warning("Please load a scenario or initialize matrices before generating analysis image.")
    else:
        with st.spinner("Generating analysis visualization..."):
            ds.visualize_results()
        st.success("✅ Analysis image generated!")

latest = get_latest_analysis_image()
if latest:
    st.markdown("### 📊 Latest Analysis Visualization")
    st.caption(f"Generated: {latest}")
    st.image(latest, use_container_width=True)
else:
    st.info("No analysis image found yet. Click 'Generate Analysis Image' to create one.")

# Wait-For Summary
render_wait_for_summary(ds)

# Legend
with st.expander("How to interpret results"):
    st.markdown(
        "- Deadlock means there is a cycle in the wait-for relationships between processes.\n"
        "- If deadlock is detected, try a recovery method:\n"
        "  - Process Termination: kills a low-priority deadlocked process to free resources.\n"
        "  - Resource Preemption: takes one unit from a deadlocked process to unblock others.\n"
        "  - Aging-Based: keeps the most aged/high-priority process, terminates others.\n"
        "- Resource Utilization helps indicate how tight the system is; very high utilization increases deadlock risk."
    )

