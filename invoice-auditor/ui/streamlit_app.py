"""
AI Invoice Auditor Dashboard (Vibrant Next-Gen SaaS Edition)
- Vibrant UI with glassmorphism, mesh gradients, and material icons
- FIXED: Ultra-robust Auto-Detect looping mechanism with visual countdown
- FIXED: Prevents st.rerun() from skipping files during processing
"""

import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime
import json
import sys
import time
from streamlit_option_menu import option_menu

# --- Imports ---
sys.path.append(str(Path(__file__).parent.parent))
from workflow.invoice_workflow import InvoiceAuditorWorkflow
from agents.monitor_agent import MonitorAgent

# --- Page Config ---
st.set_page_config(
    page_title="AI Invoice Auditor",
    layout="wide",
    initial_sidebar_state="collapsed",
    page_icon="⚡"
)

# --- Custom Styles (Vibrant Next-Gen UI) ---
def apply_custom_styles():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
        
        html, body, [class*="css"] { font-family: 'Outfit', sans-serif !important; }
        [data-testid="stHeader"], [data-testid="stToolbar"], .stAppDeployButton, #MainMenu, footer { display: none !important; }
        
        .block-container { padding-top: 2rem !important; max-width: 1200px !important; }

        .stApp {
            background-color: #fdfdfd;
            background-image: 
                radial-gradient(at 10% 10%, hsla(265, 100%, 94%, 1) 0px, transparent 50%),
                radial-gradient(at 90% 10%, hsla(331, 100%, 94%, 1) 0px, transparent 50%),
                radial-gradient(at 50% 50%, hsla(199, 100%, 92%, 1) 0px, transparent 50%),
                radial-gradient(at 20% 90%, hsla(43, 100%, 94%, 1) 0px, transparent 50%);
            background-attachment: fixed;
        }
        
        h1 {
            background: linear-gradient(135deg, #7e22ce 0%, #ec4899 50%, #f97316 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800 !important;
            letter-spacing: -1px;
            font-size: 3rem !important;
            margin-bottom: 0px !important;
        }
        h2 { color: #1e1b4b !important; font-weight: 700 !important; font-size: 1.8rem !important; }
        h3 { color: #312e81 !important; font-weight: 600 !important; }
        
        [data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.6);
            backdrop-filter: blur(12px);
            border-radius: 20px;
            padding: 1.5rem;
            box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.8);
            border-left: 5px solid #ec4899; 
            transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        }
        [data-testid="stMetric"]:nth-child(2) { border-left-color: #8b5cf6; }
        [data-testid="stMetric"]:hover { transform: translateY(-5px) scale(1.02); box-shadow: 0 15px 35px 0 rgba(236, 72, 153, 0.15); }
        [data-testid="stMetricValue"] {
            color: #1e1b4b !important; font-weight: 800 !important; font-size: 2.8rem !important;
            background: linear-gradient(90deg, #1e1b4b, #4338ca); -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        }
        [data-testid="stMetricLabel"] { color: #6b7280 !important; font-weight: 600 !important; font-size: 1.1rem !important; letter-spacing: 0.5px; }

        .stButton > button {
            background: linear-gradient(135deg, #8b5cf6 0%, #ec4899 100%); color: white !important; border: none; border-radius: 12px;
            padding: 0.8rem 1.8rem; font-weight: 700; font-size: 1.05rem; letter-spacing: 0.5px; box-shadow: 0 10px 20px -5px rgba(236, 72, 153, 0.4);
            transition: all 0.3s ease;
        }
        .stButton > button:hover { transform: translateY(-3px); box-shadow: 0 15px 25px -5px rgba(236, 72, 153, 0.6); background: linear-gradient(135deg, #7c3aed 0%, #db2777 100%); }
        [data-testid="baseButton-secondary"] { background: rgba(255, 255, 255, 0.8); color: #374151 !important; border: 1px solid rgba(139, 92, 246, 0.3); box-shadow: 0 4px 6px rgba(0,0,0,0.02); }
        [data-testid="baseButton-secondary"]:hover { background: #fdf4ff; border-color: #d946ef; color: #a21caf !important; }

        .stExpander { background: rgba(255, 255, 255, 0.7) !important; backdrop-filter: blur(10px); border-radius: 16px; border: 1px solid rgba(255,255,255,0.6); box-shadow: 0 8px 24px rgba(149, 157, 165, 0.08); margin-bottom: 1rem; overflow: hidden; transition: all 0.3s ease; }
        .stExpander:hover { border: 1px solid rgba(217, 70, 239, 0.4); }
        .stExpander > summary { font-weight: 700 !important; color: #312e81; padding: 1.2rem; font-size: 1.1rem; background: rgba(255, 255, 255, 0.5); }
        
        [data-testid="stChatMessage"] { background: rgba(255, 255, 255, 0.8); backdrop-filter: blur(5px); border: 1px solid rgba(255,255,255,0.5); border-radius: 16px; box-shadow: 0 4px 15px rgba(0,0,0,0.03); padding: 1.2rem; margin-bottom: 1rem; }
        .st-emotion-cache-1q82h82.e1lfzwz53{
        font-size:15px !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

# --- Initialization ---
if 'workflow' not in st.session_state:
    st.session_state.workflow = InvoiceAuditorWorkflow()
    st.session_state.processed_results = []
    st.session_state.current_result = None
    
    # Init Monitor Agent securely
    try:
        st.session_state.monitor = MonitorAgent(incoming_dir="./data/incoming")
    except TypeError:
        st.session_state.monitor = MonitorAgent(watch_path="./data/incoming")
        
    st.session_state.known_files = set()
    st.session_state.monitoring_active = False 
    
    # Pre-cache existing files so it doesn't process old files on startup
    try:
        current_files = st.session_state.monitor.fetch_invoices()
        st.session_state.known_files = {f.name for f in current_files}
    except Exception as e:
        print(f"Startup note: {e}")

# Apply styles globally
apply_custom_styles()

# --- Header ---
st.markdown("<h1>AuditStream : AI Auditor Hub</h1>", unsafe_allow_html=True)
st.caption("AI Based Invoice Auditor")
st.write("") 

# --- TOP NAVBAR ---
selected_tab = option_menu(
    menu_title=None,
    options=["Workspace", "Intervention", "Neural Chat", "Archive"],
    icons=["cloud-arrow-up-fill", "shield-fill-exclamation", "stars", "folder-symlink-fill"], 
    default_index=0,
    orientation="horizontal",
    styles={
        "container": { "width": "100%", "padding": "0.5rem", "background": "rgba(255, 255, 255, 0.7)", "backdrop-filter": "blur(10px)", "border-radius": "100px", "border": "1px solid rgba(255,255,255,0.8)", "box-shadow": "0 10px 30px -10px rgba(139, 92, 246, 0.15)", },
        "icon": {"color": "#a855f7", "font-size": "1.2rem"}, 
        "nav-link": { "font-family": "'Outfit', sans-serif", "font-size": "1rem", "font-weight": "600", "text-align": "center", "margin": "0px 8px", "padding": "0.7rem 1rem", "color": "#4b5563", "border-radius": "50px", "transition": "all 0.3s cubic-bezier(0.4, 0, 0.2, 1)", "white-space": "nowrap" },
        "nav-link-selected": { "background": "linear-gradient(135deg, #8b5cf6 0%, #d946ef 100%)", "color": "#ffffff", "box-shadow": "0 8px 20px -5px rgba(217, 70, 239, 0.4)" }
    }
)

st.markdown("<br>", unsafe_allow_html=True)

# --- Dynamic RAG Metrics ---
try:
    current_rag_stats = st.session_state.workflow.get_rag_pipeline().get_stats()
    display_docs = current_rag_stats.get('total_documents', 0)
    display_chunks = current_rag_stats.get('total_chunks', 0)
except:
    display_docs, display_chunks = 0, 0

col1, col2 = st.columns(2)
with col1:
    st.metric("Documents Synchronized", display_docs, delta="Database Active", delta_color="normal")
with col2:
    st.metric("Neural Vectors Indexed", display_chunks, delta="Synced", delta_color="normal")

st.markdown("<br>", unsafe_allow_html=True)


# ==============================================================================
# TAB 1: Upload & Process
# ==============================================================================
if selected_tab == "Workspace":
    
    col_l, col_r = st.columns([1.5, 1])
    with col_l:
        st.header(":material/upload_file: Active Workspace")
        st.caption("Ingest financial payloads for multi-agent analysis.")
    with col_r:
        upload_mode = st.radio(
            "Ingestion Method:",
            ["Manual Upload", "Auto-Detect"],
            horizontal=True,
            label_visibility="collapsed"
        )
    st.write("")
    
    # ---------------------------------------------------------
    # ROUTE A: MANUAL UPLOAD
    # ---------------------------------------------------------
    if upload_mode == "Manual Upload":
        with st.container(border=True):
            uploaded_file = st.file_uploader(
                "Supported formats: PDF, DOCX, PNG, JPG",
                type=['pdf', 'docx', 'png', 'jpg', 'jpeg']
            )
            
            if uploaded_file:
                col_info, col_btn = st.columns([3, 1])
                with col_info:
                    st.info(f":material/description: Target Acquired: **{uploaded_file.name}**")
                with col_btn:
                    st.write("") 
                    if st.button("Initialize Scan", type="primary", use_container_width=True):
                        upload_path = Path("./data/incoming") / uploaded_file.name
                        upload_path.parent.mkdir(parents=True, exist_ok=True)
                        with open(upload_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        
                        with st.spinner("AI Agents are dismantling and validating document structure..."):
                            result = st.session_state.workflow.process_invoice(str(upload_path))
                        
                        st.session_state.processed_results.append(result)
                        st.session_state.current_result = result
                        st.success("Sequence Completed Successfully!")
                        st.rerun()
                        
    # ---------------------------------------------------------
    # ROUTE B: AUTO-DETECT FOLDER MONITORING
    # ---------------------------------------------------------
    else: 
        with st.container(border=True):
            st.markdown("#### :material/sync: Live Folder Monitoring")
            st.caption("Drop files directly into the `./data/incoming` directory to trigger the neural pipeline.")
            
            # 1. Check folder validity
            try:
                files = st.session_state.monitor.fetch_invoices()
                if files:
                    st.write(f":material/folder_open: Detected {len(files)} existing file(s) in payload directory.")
                else:
                    st.info(":material/drafts: Directory is currently empty.")
            except Exception as e:
                st.error(f"Error accessing directory: {e}")
                files = []
            
            st.markdown("---")
            
            # 2. Start/Stop Controls
            if not st.session_state.monitoring_active:
                if st.button(":material/play_circle: ENGAGE MONITORING", type="primary", use_container_width=True):
                    st.session_state.monitoring_active = True
                    st.rerun()
            else:
                if st.button(":material/stop_circle: DISENGAGE MONITORING", type="secondary", use_container_width=True):
                    st.session_state.monitoring_active = False
                    st.rerun()
                    
            # 3. The Live Loop Logic
            st.write("")
            if st.session_state.monitoring_active:
                st.success(":material/sensors: **SYSTEM LIVE** - Sensors active. Scanning for new data...")
                
                # Compare current folder state against known state
                current_file_names = {f.name for f in files}
                new_files = current_file_names - st.session_state.known_files
                
                if new_files:
                    # Immediately update known files to prevent double-processing
                    st.session_state.known_files = current_file_names
                    processed_any = False
                    
                    # Process files one by one
                    for file_name in new_files:
                        target_path = next(f for f in files if f.name == file_name)
                        
                        try:
                            with st.spinner(f"Neural Processing Engaged for: {file_name}..."):
                                result = st.session_state.workflow.process_invoice(str(target_path))
                                
                                if result and isinstance(result, dict):
                                    st.session_state.processed_results.append(result)
                                    st.session_state.current_result = result
                                    st.success(f":material/check_circle: Completed extraction for: {file_name}")
                                    processed_any = True
                                else:
                                    st.error(f":material/error: Pipeline returned invalid state for {file_name}")
                                    st.session_state.monitoring_active = False  # Halt on error
                                    
                        except Exception as e:
                            st.error(f":material/error: Critical failure processing {file_name} -> {e}")
                            st.session_state.monitoring_active = False # Halt on error
                            
                    # Once all files are processed, safely restart the UI
                    if processed_any:
                        time.sleep(1.5)
                        st.rerun()
                        
                elif st.session_state.monitoring_active:
                    # Visual Countdown (No files found, looping safely)
                    countdown_placeholder = st.empty()
                    for i in range(5, 0, -1):
                        countdown_placeholder.info(f":material/timer: Next automated scan in {i} seconds...")
                        time.sleep(1)
                    countdown_placeholder.empty()
                    st.rerun()
            else:
                st.error(":material/pause_circle: **SYSTEM PAUSED** - Click Engage to resume automatic intake.")

    
    # --- Live Diagnostics View ---
    if 'current_result' in st.session_state and st.session_state.current_result:
        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader(":material/monitoring: Live Diagnostics")
        
        result = st.session_state.current_result
        invoice_data = result.get('invoice_data', {})
        validation = result.get('validation_result', {})
        
        if result.get('status') == 'awaiting_human_review':
            st.error(":material/front_hand: **WORKFLOW HALTED: Confidence threshold not met.**")
            st.info("Route to the 'Intervention' tab to resolve anomalies.")
            
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Reference ID", invoice_data.get('invoice_no', 'N/A'))
            with c2: st.metric("Calculated Total", f"{invoice_data.get('currency', '')} {invoice_data.get('total_amount', 0)}")
            with c3: st.metric("System State", "PAUSED", delta="Review Required", delta_color="inverse")
            
            with st.expander(":material/warning: View Critical Anomalies", expanded=True):
                for disc in validation.get('discrepancies', []):
                    st.error(f":material/flag: {disc.get('message')}")
        else:
            c1, c2, c3, c4 = st.columns(4)
            with c1: st.metric("Reference ID", invoice_data.get('invoice_no', 'N/A'))
            with c2: st.metric("Calculated Total", f"{invoice_data.get('currency', '')} {invoice_data.get('total_amount', 0)}")
            with c3: st.metric("Extracted Items", len(invoice_data.get('line_items', [])))
            
            rec = validation.get('recommendation', 'unknown').upper()
            with c4:
                if validation.get('human_override'):
                    st.metric("Final Verdict", "OVERRIDDEN", delta=f"{rec}", delta_color="off")
                elif rec == 'APPROVE':
                    st.metric("Final Verdict", "CLEARED", delta="Approve", delta_color="normal")
                elif rec == 'REJECT':
                    st.metric("Final Verdict", "DENIED", delta="Reject", delta_color="inverse")
                else:
                    st.metric("Final Verdict", rec)
            
            st.markdown("<hr style='border: 1px dashed rgba(139, 92, 246, 0.3);'>", unsafe_allow_html=True)
            
            col_l, col_r = st.columns(2)
            with col_l:
                with st.expander(":material/receipt_long: Payload Extraction Map", expanded=True):
                    st.write(f"**Vendor:** {invoice_data.get('vendor_name', 'N/A')}")
                    st.write(f"**Date:** {invoice_data.get('invoice_date', 'N/A')}")
                    st.write(f"**PO Linking:** {invoice_data.get('po_number', 'N/A')}")
                    st.markdown("---")
                    if invoice_data.get('line_items'):
                        st.dataframe(pd.DataFrame(invoice_data['line_items']), use_container_width=True, hide_index=True)
            
            with col_r:
                with st.expander(":material/policy: Security & Rule Validation", expanded=True):
                    discrepancies = validation.get('discrepancies', [])
                    if discrepancies:
                        for disc in discrepancies:
                            sev = disc.get('severity', 'info')
                            if sev == 'error': st.error(f"**{disc.get('field')}**: {disc.get('message')}")
                            elif sev == 'warning': st.warning(f"**{disc.get('field')}**: {disc.get('message')}")
                            else: st.info(f"**{disc.get('field')}**: {disc.get('message')}")
                    else:
                        st.success(":material/verified: Perfect pass. Zero heuristic anomalies detected.")

            with st.expander(":material/neurology: Agent Cognitive Summary"):
                if validation.get('human_override'):
                    ho = validation['human_override']
                    st.warning(f":material/admin_panel_settings: **Admin Override**: System recommendation altered to {ho.get('decision', 'N/A').upper()}")
                    st.caption(f"Trace Log: {ho.get('reason', '')}")
                    st.markdown("---")
                st.markdown(result.get('report_text', ''))


# ==============================================================================
# TAB 2: Human Review
# ==============================================================================
elif selected_tab == "Intervention":
    st.header(":material/admin_panel_settings: Intervention Dashboard")
    st.caption("Resolve anomalies and govern the AI workflow routing.")
    
    review_queue = st.session_state.workflow.get_review_queue()
    
    if review_queue:
        st.error(f":material/notification_important: **{len(review_queue)} workflow(s) suspended.** Human clearance required.")
        st.write("")
        
        for idx, item in enumerate(review_queue):
            state = item.get('state', {})
            inv_data = state.get('invoice_data', {})
            val = state.get('validation_result', {})
            inv_no = inv_data.get('invoice_no', 'Unknown')
            
            with st.expander(f"Suspended Thread: {inv_no} | Vendor: {inv_data.get('vendor_name', 'Unknown')}", expanded=True):
                st.markdown("#### :material/error: System Flags")
                discrepancies = val.get('discrepancies', [])
                for disc in discrepancies:
                    sev = disc.get('severity', 'info')
                    if sev == 'error': st.error(disc.get('message'))
                    else: st.warning(disc.get('message'))
                
                st.markdown("#### :material/database: Raw Data Snapshot")
                c1, c2, c3 = st.columns(3)
                c1.write(f"**Value:** {inv_data.get('currency', '')} {inv_data.get('total_amount', 0)}")
                c2.write(f"**Items:** {len(inv_data.get('line_items', []))}")
                c3.write(f"**Date:** {inv_data.get('invoice_date', 'N/A')}")
                if inv_data.get('line_items'):
                    st.dataframe(pd.DataFrame(inv_data['line_items']), use_container_width=True, hide_index=True)
                
                st.markdown("<hr style='border: 1px solid #e5e7eb;'>", unsafe_allow_html=True)
                
                st.markdown("#### :material/terminal: Command Override")
                col_action, col_reason, col_submit = st.columns([1, 2, 1])
                
                with col_action:
                    decision = st.selectbox("Directive", ["Approve", "Reject"], key=f"dec_{inv_no}_{idx}")
                with col_reason:
                    reason = st.text_input("Compliance Audit Trail Justification", placeholder="Required for SOC2 logs...", key=f"rsn_{inv_no}_{idx}")
                with col_submit:
                    st.write("") 
                    if st.button("Execute Override", key=f"exec_{inv_no}_{idx}", type="primary", use_container_width=True):
                        if reason.strip():
                            decision_val = decision.lower()
                            state['validation_result']['recommendation'] = decision_val
                            state['validation_result']['human_override'] = {
                                'decision': decision_val,
                                'reason': reason,
                                'original_recommendation': 'manual_review',
                                'timestamp': datetime.now().isoformat()
                            }
                            
                            with st.spinner(f"Force-resolving thread {inv_no}..."):
                                final_state = st.session_state.workflow.resume_workflow(state)
                                st.session_state.processed_results.append(final_state)
                                st.session_state.current_result = final_state
                                st.session_state.workflow.remove_from_review_queue(inv_no)
                            
                            st.success(f"Thread restored. Sequence {inv_no} complete.")
                            st.rerun()
                        else:
                            st.warning("Audit trail justification cannot be blank.")
    else:
        st.success(":material/verified_user: **All Clear.** No anomalies detected in current workflows.")


# ==============================================================================
# TAB 3: Chatbot
# ==============================================================================
elif selected_tab == "Neural Chat":
    st.header(":material/forum: RAG Database Query Agent")
    st.caption("Interact directly with the vector database using natural language.")
    
    try:
        rag_stats = st.session_state.workflow.get_rag_pipeline().get_stats()
        has_indexed_data = rag_stats.get('total_documents', 0) > 0
    except:
        has_indexed_data = False
    
    if has_indexed_data:
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        if 'pending_query' not in st.session_state:
            st.session_state.pending_query = None
        
        st.markdown("##### :material/lightbulb: Quick Inquiries")
        sc1, sc2, sc3, sc4 = st.columns(4)
        if sc1.button("Recent Flags", use_container_width=True): st.session_state.pending_query = "Summarize the most recent invoices that failed validation."
        if sc2.button("Vendor List", use_container_width=True): st.session_state.pending_query = "List all unique vendors in the database."
        if sc3.button("Total Spend", use_container_width=True): st.session_state.pending_query = "What is the total monetary volume processed?"
        if sc4.button("Clear Memory", use_container_width=True): 
            st.session_state.chat_history = []
            st.rerun()
            
        st.write("") 

        if st.session_state.pending_query:
            query = st.session_state.pending_query
            st.session_state.pending_query = None
            st.session_state.chat_history.append({'role': 'user', 'content': query})
            
            with st.spinner("Synthesizing vectors..."):
                res = st.session_state.workflow.get_rag_pipeline().query(query, evaluate=False)
            st.session_state.chat_history.append({'role': 'assistant', 'content': res['answer'], 'sources': res.get('sources', [])})

        chat_container = st.container(height=500, border=False)
        with chat_container:
            if len(st.session_state.chat_history) == 0:
                st.info(":material/chat_bubble: Agent is online and awaiting prompt.")
            for msg in st.session_state.chat_history:
                if msg['role'] == 'user':
                    with st.chat_message("user", avatar="👤"):
                        st.write(msg['content'])
                else:
                    with st.chat_message("assistant", avatar="⚡"):
                        st.write(msg['content'])
                        if msg.get('sources'):
                            st.caption(f":material/link: Memory nodes: {', '.join(msg['sources'])}")

        user_query = st.chat_input("Input sequence to query database matrix...")
        if user_query:
            st.session_state.chat_history.append({'role': 'user', 'content': user_query})
            with st.spinner("Synthesizing vectors..."):
                res = st.session_state.workflow.get_rag_pipeline().query(user_query, evaluate=False)
            st.session_state.chat_history.append({'role': 'assistant', 'content': res['answer'], 'sources': res.get('sources', [])})
            st.rerun()
            
    else:
        st.info(":material/hourglass_empty: Vector Database is cold.")
        st.caption("Push at least one document through the Workspace to initialize the RAG matrix.")


# ==============================================================================
# TAB 4: Audit Reports
# ==============================================================================
elif selected_tab == "Archive":
    st.header(":material/inventory_2: Immutable Audit Ledger")
    st.caption("Explore serialized JSON logs of all finalized transactions.")
    
    reports_path = Path("./outputs/reports")
    if reports_path.exists():
        report_files = sorted(list(reports_path.glob("*.json")), key=lambda x: x.stat().st_mtime, reverse=True)
        
        if report_files:
            if 'selected_report' not in st.session_state:
                st.session_state.selected_report = None
                
            col_idx, col_view = st.columns([1, 2.5])
            
            with col_idx:
                st.markdown("#### Index Directory")
                with st.container(height=600, border=True):
                    for file in report_files:
                        try:
                            with open(file, 'r') as f:
                                r_data = json.load(f)
                            summ = r_data.get('invoice_summary', r_data.get('full_data', {}).get('invoice_data', {}))
                            inv_id = summ.get('invoice_no', 'Unknown')
                            ven = summ.get('vendor_name', 'Unknown')
                            
                            label = f"📄 {inv_id}\n👤 {ven[:15]}"
                            if st.button(label, key=f"r_{file.name}", use_container_width=True):
                                st.session_state.selected_report = r_data
                        except: pass
            
            with col_view:
                if st.session_state.selected_report:
                    rep = st.session_state.selected_report
                    summ = rep.get('invoice_summary', rep.get('full_data', {}).get('invoice_data', {}))
                    
                    st.markdown("#### :material/manage_search: Deep Inspection")
                    with st.container(border=True):
                        c1, c2, c3 = st.columns(3)
                        c1.metric("Identifier", summ.get('invoice_no', 'N/A'))
                        c2.metric("Total Load", f"{summ.get('currency', '')} {summ.get('total_amount', 0)}")
                        
                        rec = rep.get('recommendation', rep.get('full_data', {}).get('validation_result', {}).get('recommendation', 'N/A')).upper()
                        if rec == 'APPROVE': c3.metric("System Route", "CLEARED")
                        elif rec == 'REJECT': c3.metric("System Route", "DENIED")
                        else: c3.metric("System Route", rec)
                        
                        st.write(f"**Entity Origin:** {summ.get('vendor_name', 'N/A')}  |  **Timestamp:** {rep.get('generated_at', 'N/A')}")
                        
                        if rep.get('human_verified'):
                            st.warning(":material/verified_user: **SECURITY NOTE:** This trace contains a manual human override.")
                    
                    c_left, c_right = st.columns(2)
                    with c_left:
                        with st.expander(":material/code: Developer JSON Payload"):
                            st.json(rep)
                    with c_right:
                        with st.expander(":material/subject: System Narrative"):
                            st.write(rep.get('report', 'N/A'))
                else:
                    st.info(":material/touch_app: Select a node from the Index Directory to inspect its telemetry.")
        else:
            st.info("Ledger is currently empty.")
    else:
        st.warning("Archive path `./outputs/reports` not detected.")