"""
Configuration constants for the UI.
"""

CSS_STYLES = """
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800;900&display=swap');
    h1, h2, h3, h4, h5, h6 { font-family: 'Orbitron', sans-serif !important; color: #065f46 !important; }
    .stApp h1 { font-family: 'Orbitron', sans-serif !important; font-weight: 800 !important; font-size: 2.5rem !important; letter-spacing: 1px; background: linear-gradient(135deg, #065f46 0%, #059669 50%, #10b981 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
    .stApp { background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 50%, #bbf7d0 100%); }
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #065f46 0%, #047857 40%, #059669 100%); color: #ecfdf5; }
    [data-testid="stSidebar"] * { color: #ecfdf5 !important; }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: #a7f3d0 !important; }
    .stButton>button { background: linear-gradient(135deg, #10b981 0%, #059669 100%); color: #ffffff; border-radius: 12px; border: 2px solid #34d399; font-weight: 600; transition: all 0.3s ease; box-shadow: 0 4px 6px rgba(16, 185, 129, 0.2); }
    .stButton>button:hover { background: linear-gradient(135deg, #059669 0%, #047857 100%); border-color: #10b981; transform: translateY(-2px); box-shadow: 0 6px 12px rgba(16, 185, 129, 0.3); }
    .stDataFrame { border-radius: 12px; border: 2px solid #a7f3d0; background: #ffffff; box-shadow: 0 2px 8px rgba(16, 185, 129, 0.1); }
    [data-testid="stMetricValue"] { color: #059669; font-weight: 700; }
    [data-testid="stMetricLabel"] { color: #047857; }
    h2 { font-weight: 600 !important; }
    h3 { font-weight: 500 !important; }
    .badge { display:inline-block; padding: 0.3rem 0.7rem; border-radius: 20px; font-size: 0.85rem; font-weight: 600; margin-left: 0.5rem; vertical-align: middle; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
    .badge-success { background: linear-gradient(135deg, #10b981, #059669); color: #fff; }
    .badge-danger { background: linear-gradient(135deg, #ef4444, #dc2626); color: #fff; }
    .badge-info { background: linear-gradient(135deg, #06b6d4, #0891b2); color: #fff; }
    .badge-warn { background: linear-gradient(135deg, #f59e0b, #d97706); color: #fff; }
"""

SCENARIOS = {
    1: "1) Simple Circular Wait (3P, 3R)",
    2: "2) Complex Deadlock (4P, 4R)",
    3: "3) Banker's Test (5P, 3R)",
}

