"""
Action handlers and utility functions for the UI.
"""

import os
import glob
import numpy as np
import streamlit as st

from deadlock_system.core import DeadlockSystem


def is_initialized(ds: DeadlockSystem) -> bool:
    """Check if the deadlock system is properly initialized."""
    try:
        return (
            (ds.num_processes or 0) > 0
            and (ds.num_resources or 0) > 0
            and ds.allocation is not None
            and ds.max_need is not None
            and ds.request is not None
            and ds.available is not None
        )
    except Exception:
        return False


def get_latest_analysis_image() -> str | None:
    """Get the most recently generated analysis image."""
    matches = glob.glob("deadlock_analysis_*.png")
    return max(matches, key=os.path.getmtime) if matches else None

def reset_metrics(ds: DeadlockSystem):
    """Reset detection/recovery metrics (use when loading new scenarios)."""
    ds.metrics.update({
        'detection_time': 0,
        'recovery_time': 0,
        'processes_terminated': 0,
        'resources_preempted': 0,
        'deadlocked_processes': [],
        'recovery_method': '',
        'total_time': 0,
    })


def handle_detection(ds: DeadlockSystem, method: str, method_name: str, detect_func):
    """Handle deadlock detection with unified logic."""
    if not is_initialized(ds):
        st.warning("⚠️ Please load a scenario or initialize matrices before running detection.")
        return
    
    # Clear previous recovery metrics when starting a new detection
    ds.metrics['recovery_method'] = ''
    ds.metrics['recovery_time'] = 0
    ds.metrics['processes_terminated'] = 0
    ds.metrics['resources_preempted'] = 0
    ds.metrics['total_time'] = 0
    
    with st.spinner(f"Running {method_name} detection..."):
        dead = detect_func()
    st.session_state["last_detection_method"] = method
    
    if dead:
        processes = [f"P{p}" for p in ds.metrics['deadlocked_processes']]
        st.error(f"🔴 Deadlock detected: {processes}")
    else:
        st.success("🟢 No deadlock detected - System is safe!")


def handle_recovery(ds: DeadlockSystem, method_name: str, recovery_func):
    """Handle deadlock recovery with unified logic."""
    if not is_initialized(ds):
        st.warning("⚠️ Please load a scenario first.")
        return
    if not ds.metrics.get("deadlocked_processes"):
        st.warning("⚠️ No deadlock detected. Please run detection first.")
        return
    
    # Preserve original detection time before recovery
    original_detection_time = ds.metrics.get('detection_time', 0)
    
    with st.spinner(f"Recovering via {method_name}..."):
        recovery_func()
    st.success(f"✅ {method_name} completed in {ds.metrics.get('recovery_time', 0):.4f}s")
    
    # Re-check system state (preserve original detection time)
    method = st.session_state.get("last_detection_method", "wfg")
    if is_initialized(ds):
        with st.spinner("Re-checking system state after recovery..."):
            if method == "rag":
                ds.detect_deadlock_rag()
            elif method == "bankers":
                ds.detect_deadlock_bankers()
            else:
                ds.detect_deadlock_waitfor()
        
        # Restore original detection time and calculate total time
        ds.metrics['detection_time'] = original_detection_time
        ds.metrics['total_time'] = original_detection_time + ds.metrics.get('recovery_time', 0)
        
        st.rerun()


def parse_analysis_report(report: str) -> dict:
    """Parse analysis report into sections."""
    lines = report.split('\n')
    sections = {}
    current_section = None
    current_content = []
    
    for line in lines:
        if '=' in line and len(line.strip()) > 10 and line.strip().count('=') > 10:
            if current_section:
                sections[current_section] = '\n'.join(current_content)
            current_section = line.strip().replace('=', '').strip()
            current_content = []
        else:
            current_content.append(line)
    if current_section:
        sections[current_section] = '\n'.join(current_content)
    return sections


def get_resource_distribution(ds: DeadlockSystem) -> list:
    """Calculate resource distribution data."""
    if (ds.num_resources or 0) == 0:
        return []
    
    res_data = []
    for r in range(int(ds.num_resources)):
        total_r = int(ds.available[r]) + int(np.sum(ds.allocation[:, r]))
        alloc_r = int(np.sum(ds.allocation[:, r]))
        avail_r = int(ds.available[r])
        res_data.append({
            "Resource": f"R{r}",
            "Total": total_r,
            "Allocated": alloc_r,
            "Available": avail_r,
            "Utilization %": f"{(alloc_r/total_r*100):.1f}" if total_r > 0 else "0.0"
        })
    return res_data

