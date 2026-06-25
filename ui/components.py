"""
UI rendering components for the Streamlit application.
"""

import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from deadlock_system.core import DeadlockSystem
from ui.config import CSS_STYLES
from ui.handlers import is_initialized, parse_analysis_report, get_resource_distribution


def inject_css():
    """Inject CSS styles into the page."""
    components.html(
        f"""
        <script>
        (function() {{
            const targetDoc = window.parent.document;
            const fontLink = targetDoc.createElement('link');
            fontLink.href = 'https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800;900&display=swap';
            fontLink.rel = 'stylesheet';
            targetDoc.head.appendChild(fontLink);
            const style = targetDoc.createElement('style');
            style.textContent = `{CSS_STYLES}`;
            targetDoc.head.appendChild(style);
        }})();
        </script>
        """,
        height=0, width=0,
    )


def create_matrix_editor(matrix, num_processes, num_resources, title, caption, key):
    """Create an editable DataFrame for a matrix."""
    df = pd.DataFrame(
        matrix,
        index=[f"P{i}" for i in range(num_processes)],
        columns=[f"R{j}" for j in range(num_resources)]
    )
    st.markdown(f"### {title}")
    st.caption(caption)
    edited = st.data_editor(df, use_container_width=True, key=key)
    return edited.values.astype(int)


def render_status_banner(ds: DeadlockSystem):
    """Render the status overview banner."""
    if not (ds.metrics and is_initialized(ds)):
        return
    
    deadlocked = list(ds.metrics.get("deadlocked_processes", []))
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if deadlocked:
            st.error("🔴 **Deadlock Detected**")
        else:
            st.success("🟢 **System Safe**")
    with col2:
        st.metric("Deadlocked Processes", len(deadlocked))
    with col3:
        st.metric("Detection Time", f"{ds.metrics.get('detection_time', 0):.4f}s")
    with col4:
        method = ds.metrics.get("recovery_method", "")
        st.metric("Recovery Method", method[:15] + "..." if method else "None")


def render_matrices(ds: DeadlockSystem):
    """Render editable system matrices."""
    if not ((ds.num_processes or 0) > 0 and (ds.num_resources or 0) > 0):
        st.info("Load a predefined scenario or initialize custom matrices from the sidebar.")
        return
    
    with st.expander("📖 What do these matrices mean?", expanded=False):
        st.markdown("""
        **Allocation Matrix**: Shows how many units of each resource are currently allocated to each process.
        **Max Need Matrix**: Shows the maximum number of units each process will ever need.
        **Request Matrix**: Shows how many units each process is currently requesting.
        **Available Vector**: Shows how many units of each resource are currently available.
        """)
    
    c1, c2 = st.columns(2)
    with c1:
        ds.allocation = create_matrix_editor(
            ds.allocation, ds.num_processes, ds.num_resources,
            "📦 Allocation Matrix", "Current resources allocated to each process", "alloc_editor"
        )
        ds.max_need = create_matrix_editor(
            ds.max_need, ds.num_processes, ds.num_resources,
            "📊 Max Need Matrix", "Maximum resources each process will need", "max_editor"
        )
    with c2:
        ds.request = create_matrix_editor(
            ds.request, ds.num_processes, ds.num_resources,
            "🔔 Request Matrix", "Resources each process is currently requesting", "req_editor"
        )
        avail_df = pd.DataFrame(
            [ds.available],
            columns=[f"R{j}" for j in range(ds.num_resources)],
            index=["Available"]
        )
        st.markdown("### ✅ Available Resources")
        st.caption("Currently available units of each resource")
        edited_avail = st.data_editor(avail_df, use_container_width=True, key="avail_editor")
        ds.available = edited_avail.values[0].astype(int)


def render_metrics(ds: DeadlockSystem):
    """Render system metrics panel."""
    if not (ds.metrics and is_initialized(ds)):
        st.info("Load a scenario and run detection to view metrics.")
        return
    
    deadlocked = list(ds.metrics.get("deadlocked_processes", []))
    
    # Process status
    if (ds.num_processes or 0) > 0:
        st.markdown("#### Process Status")
        dead_set = set(deadlocked)
        status_rows = [
            {"Process": f"P{i}", "Status": "🔴 Deadlocked" if i in dead_set else "🟢 Safe"}
            for i in range(int(ds.num_processes))
        ]
        st.dataframe(status_rows, hide_index=True, use_container_width=True)
    
    # Resource utilization
    if (ds.num_processes or 0) > 0 and (ds.num_resources or 0) > 0 and ds.available is not None:
        st.markdown("#### Resource Utilization")
        allocated = int(np.sum(ds.allocation))
        available = int(np.sum(ds.available))
        total = allocated + available
        util_pct = (allocated / total * 100) if total > 0 else 0.0
        util_color = "#10b981" if util_pct < 60 else "#f59e0b" if util_pct < 85 else "#ef4444"
        st.markdown(
            f"<div style='text-align: center; padding: 1rem; background: linear-gradient(135deg, #ecfdf5, #d1fae5); border-radius: 12px; border: 2px solid {util_color};'>"
            f"<h4 style='color: #065f46; margin: 0;'>{allocated} / {total} units</h4>"
            f"<p style='color: {util_color}; font-size: 1.2rem; font-weight: bold; margin: 0.5rem 0 0 0;'>{util_pct:.1f}% Utilized</p></div>",
            unsafe_allow_html=True,
        )
    
    # Detailed metrics
    with st.expander("📈 Detailed Metrics", expanded=False):
        metrics = {
            "Status": "Deadlock Detected" if deadlocked else "Safe",
            "Processes in Deadlock": ", ".join([f"P{p}" for p in deadlocked]) if deadlocked else "None",
            "Detection Time (s)": f"{ds.metrics.get('detection_time', 0):.4f}",
            "Recovery Method": ds.metrics.get("recovery_method", "") or "None",
            "Recovery Time (s)": f"{ds.metrics.get('recovery_time', 0):.4f}",
            "Processes Terminated": str(ds.metrics.get("processes_terminated", 0)),
            "Resources Preempted": str(ds.metrics.get("resources_preempted", 0)),
            "Total Resolution Time (s)": f"{(ds.metrics.get('detection_time', 0) + ds.metrics.get('recovery_time', 0)):.4f}",
        }
        st.dataframe([{"Metric": k, "Value": v} for k, v in metrics.items()], hide_index=True, use_container_width=True)


def render_analysis_report(ds: DeadlockSystem, report: str):
    """Render the analysis report in a user-friendly format."""
    st.markdown("### 📈 Parameter Analysis Report")
    sections = parse_analysis_report(report)
    
    # Resource utilization
    if "PARAMETER ANALYSIS" in sections:
        st.markdown("#### 💡 Resource Utilization")
        util_lines = [l for l in sections["PARAMETER ANALYSIS"].split('\n') 
                     if any(x in l for x in ['Utilization', 'Total', 'Allocated', 'Available'])]
        for line in util_lines:
            if line.strip():
                st.markdown(f"- {line.strip()}")
    
    # Detection metrics
    if ds.metrics.get('detection_time', 0) > 0:
        st.markdown("#### ⏱️ Detection Metrics")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Detection Time", f"{ds.metrics.get('detection_time', 0):.4f}s")
        with col2:
            st.metric("Deadlocked Processes", len(ds.metrics.get('deadlocked_processes', [])))
    
    # Recovery metrics
    if ds.metrics.get('recovery_method'):
        st.markdown("#### 🔧 Recovery Metrics")
        rec_col1, rec_col2, rec_col3 = st.columns(3)
        with rec_col1:
            st.metric("Recovery Method", ds.metrics.get('recovery_method', 'N/A'))
        with rec_col2:
            st.metric("Recovery Time", f"{ds.metrics.get('recovery_time', 0):.4f}s")
        with rec_col3:
            st.metric("Total Resolution Time", f"{ds.metrics.get('total_time', 0):.4f}s")
        term_col1, term_col2 = st.columns(2)
        with term_col1:
            st.metric("Processes Terminated", ds.metrics.get('processes_terminated', 0))
        with term_col2:
            st.metric("Resources Preempted", ds.metrics.get('resources_preempted', 0))
    
    # Resource distribution
    res_data = get_resource_distribution(ds)
    if res_data:
        st.markdown("#### 📦 Resource Distribution")
        st.dataframe(res_data, hide_index=True, use_container_width=True)
    
    # Full report
    with st.expander("📄 View Full Text Report"):
        st.code(report)


def render_wait_for_summary(ds: DeadlockSystem):
    """Render wait-for graph summary."""
    if not ((ds.num_processes or 0) > 0 and (ds.num_resources or 0) > 0):
        return
    
    with st.expander("Wait-For Summary (derived from current matrices)"):
        wait_for = {i: [] for i in range(int(ds.num_processes))}
        for i in range(int(ds.num_processes)):
            for j in range(int(ds.num_resources)):
                if int(ds.request[i][j]) > 0:
                    for k in range(int(ds.num_processes)):
                        if k != i and int(ds.allocation[k][j]) > 0:
                            wait_for[i].append(k)
        any_edges = any(wait_for.values())
        for p, waits in wait_for.items():
            if waits:
                st.write(f"P{p} waits for: {[f'P{q}' for q in waits]}")
        if not any_edges:
            st.write("No wait-for edges found based on current Request and Allocation.")

