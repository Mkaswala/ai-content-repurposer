"""
AI Content Repurposer Pro - Production-grade SaaS Platform.

Features:
- Multi-user authentication (Login/Registration)
- SQLite database persistence for users, history, and custom formats
- Credits and quota accounting (10 free credits for new users, 1 credit per generation)
- Live cost tracker & model telemetry
- Simulated billing & packages upgrade tab
- Clean sidebar stats, profile, and visual usage indicators
- Modern, high-end SaaS dashboard design
"""

import sys
from pathlib import Path
import streamlit as st

# Allow running via `streamlit run src/app.py` from the project root
sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.config import settings, validate_settings
from src.llm_client import estimate_cost, run_completion
from src.prompts import ALL_FORMATS, Tone, OutputFormat, build_messages, create_custom_format
from src.youtube_utils import get_youtube_transcript
from src.database import (
    register_user,
    authenticate_user,
    get_user_credits,
    add_credits,
    deduct_credit,
    add_history_entry,
    get_user_history,
    add_custom_format,
    get_user_custom_formats,
    delete_custom_format,
)

st.set_page_config(page_title="Repurposer Pro | SaaS Content Platform", page_icon="🔁", layout="wide")

# Custom CSS for SaaS aesthetics
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Outfit:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

    /* Global Page & Typography Reset */
    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        background-color: #0d0e12 !important;
        color: #e2e8f0 !important;
    }

    /* Streamlit App Header Styling */
    header[data-testid="stHeader"] {
        background-color: #0d0e12 !important;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
    }
    header[data-testid="stHeader"] * {
        color: #ffffff !important;
    }

    /* Streamlit Headers Styling */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em !important;
        color: #ffffff !important;
    }

    /* SaaS Header Gradients */
    .saas-header {
        font-family: 'Outfit', sans-serif !important;
        background: linear-gradient(135deg, #FF3B30 0%, #FF8F00 50%, #8E2DE2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.6rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        margin-bottom: 0.1rem;
    }
    .auth-title {
        font-family: 'Outfit', sans-serif !important;
        text-align: center;
        background: linear-gradient(135deg, #FF3B30 0%, #8E2DE2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }

    /* Glassmorphic Sidebar */
    section[data-testid="stSidebar"] {
        background-color: rgba(18, 20, 29, 0.7) !important;
        backdrop-filter: blur(15px) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
        padding-top: 2rem;
    }
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        font-size: 0.95rem;
        color: #a0aec0;
    }

    /* Custom Profile Card inside Sidebar */
    .profile-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.2);
    }

    /* Primary & Secondary Buttons Overhaul */
    div.stButton > button {
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        padding: 0.6rem 1.5rem !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        border: 1px solid transparent !important;
    }

    /* Primary Button Gradient & Hover Effect */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #FF3B30 0%, #E20074 100%) !important;
        color: #ffffff !important;
        border: none !important;
        box-shadow: 0 4px 14px rgba(255, 59, 48, 0.4) !important;
    }
    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(255, 59, 48, 0.6) !important;
        background: linear-gradient(135deg, #FF453A 0%, #FF2D55 100%) !important;
    }
    div.stButton > button[kind="primary"]:active {
        transform: translateY(0) !important;
    }

    /* Secondary / Outline Button Styling */
    div.stButton > button[kind="secondary"] {
        background-color: rgba(255, 255, 255, 0.04) !important;
        color: #e2e8f0 !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
    }
    div.stButton > button[kind="secondary"]:hover {
        background-color: rgba(255, 255, 255, 0.08) !important;
        border-color: rgba(255, 255, 255, 0.25) !important;
        color: #ffffff !important;
    }

    /* Tab Layout Overhaul */
    div[data-testid="stTabBar"] {
        background-color: transparent !important;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08) !important;
        gap: 20px !important;
        padding-bottom: 0px !important;
    }
    div[data-testid="stTabBar"] button[data-baseweb="tab"] {
        font-family: 'Outfit', sans-serif !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
        color: #718096 !important;
        background-color: transparent !important;
        border: none !important;
        padding: 0.8rem 1.2rem !important;
        transition: all 0.2s ease !important;
        border-bottom: 2px solid transparent !important;
    }
    div[data-testid="stTabBar"] button[data-baseweb="tab"][aria-selected="true"] {
        color: #FF3B30 !important;
        border-bottom: 2px solid #FF3B30 !important;
    }
    div[data-testid="stTabBar"] button[data-baseweb="tab"]:hover {
        color: #e2e8f0 !important;
    }

    /* Input Fields & Text Area Design */
    div[data-testid="stTextArea"] textarea, div[data-testid="stTextInput"] input {
        background-color: #161922 !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 8px !important;
        color: #e2e8f0 !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        transition: all 0.2s ease !important;
        padding: 10px 14px !important;
    }
    div[data-testid="stTextArea"] textarea:focus, div[data-testid="stTextInput"] input:focus {
        border-color: #FF3B30 !important;
        box-shadow: 0 0 0 2px rgba(255, 59, 48, 0.2) !important;
    }

    /* Output Card / Container Design */
    div[data-testid="stVerticalBlock"] > div[data-testid="stHorizontalBlock"] {
        background: #12141d;
        border-radius: 12px;
        padding: 0.5rem;
    }
    .st-emotion-cache-12w0qpk {
        background: #12141d !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
        border-radius: 12px !important;
        padding: 1.5rem !important;
        margin-bottom: 1.2rem !important;
    }

    /* Pricing & Upgrade Plan Grid */
    .pricing-card {
        background: linear-gradient(180deg, #161922 0%, #0d0e12 100%);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 16px;
        padding: 2.2rem 1.8rem;
        text-align: center;
        position: relative;
        overflow: hidden;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
    }
    .pricing-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: transparent;
        transition: all 0.3s ease;
    }
    .pricing-card:hover {
        transform: translateY(-6px);
        border-color: rgba(255, 59, 48, 0.3);
        box-shadow: 0 20px 40px rgba(255, 59, 48, 0.15);
    }
    .pricing-card:hover::before {
        background: linear-gradient(90deg, #FF3B30, #E20074);
    }
    .pricing-card h3 {
        font-size: 1.4rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        color: #ffffff;
    }
    .pricing-card h2 {
        font-size: 2.8rem;
        font-weight: 800;
        color: #ffffff;
        margin: 1rem 0;
    }
    .pricing-card p {
        color: #a0aec0;
        font-size: 0.95rem;
        line-height: 1.5;
        margin-bottom: 0.8rem;
    }
    .user-badge {
        background: linear-gradient(90deg, #FF3B30, #E20074);
        color: #ffffff;
        padding: 4px 12px;
        border-radius: 12px;
        font-weight: 700;
        font-size: 0.7rem;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        display: inline-block;
        margin-bottom: 1rem;
    }

    /* Custom Badges & Telemetry Labels */
    .telemetry-label {
        font-size: 0.8rem;
        color: #718096;
        text-transform: uppercase;
        font-weight: 600;
        letter-spacing: 0.05em;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Initialize Session State
if "user" not in st.session_state:
    st.session_state.user = None
if "outputs" not in st.session_state:
    st.session_state.outputs = {}
if "total_cost" not in st.session_state:
    st.session_state.total_cost = 0.0
if "total_calls" not in st.session_state:
    st.session_state.total_calls = 0
if "source_content" not in st.session_state:
    st.session_state.source_content = ""


def load_user_formats(user_id: int) -> list[OutputFormat]:
    """Load built-in and user-defined custom formats from the database."""
    db_formats = get_user_custom_formats(user_id)
    custom_list = []
    for df in db_formats:
        custom_list.append(
            OutputFormat(
                key=f"custom_{df['id']}",
                label=df["name"],
                system_prompt_template=df["system_prompt"],
                user_prompt_template=df["user_prompt"],
            )
        )
    return ALL_FORMATS + custom_list


def generate_one(fmt: OutputFormat, content: str, tone: Tone, input_type: str) -> bool:
    """Generate content for a specific format, billing 1 credit & logging history."""
    user = st.session_state.user
    if not user:
        return False

    # Check credit balance
    current_credits = get_user_credits(user["id"])
    if current_credits < 1:
        st.error(f"Failed to generate {fmt.label}: Insufficient credits.")
        return False

    messages = build_messages(fmt, content, tone)
    try:
        text, in_tok, out_tok = run_completion(messages)
    except Exception as e:
        st.error(f"Error calling LLM for {fmt.label}: {str(e)}")
        return False

    cost = estimate_cost(in_tok, out_tok)
    
    # Deduct credit and save to DB
    if deduct_credit(user["id"], 1):
        add_history_entry(
            user_id=user["id"],
            input_type=input_type,
            input_content=content,
            format_key=fmt.key,
            output_content=text,
            cost=cost,
        )
        st.session_state.outputs[fmt.key] = text
        st.session_state.total_cost += cost
        st.session_state.total_calls += 1
        # Update user session state credits cache
        st.session_state.user["credits"] = get_user_credits(user["id"])
        return True
    else:
        st.error(f"Transaction failed: Could not deduct credits for {fmt.label}.")
        return False


def main() -> None:
    # 1. Configuration Validation
    err = validate_settings()
    if err:
        st.error(err)
        st.stop()

    # 2. Authentication Screen
    if st.session_state.user is None:
        render_auth_screen()
        return

    # Refresh user credits cache on every run
    st.session_state.user["credits"] = get_user_credits(st.session_state.user["id"])
    user = st.session_state.user

    # Load active formats for the user
    available_formats = load_user_formats(user["id"])
    available_keys = [f.key for f in available_formats]

    # 3. Sidebar Configuration
    with st.sidebar:
        # Profile Section
        st.markdown(
            f"""
            <div class='profile-card'>
                <div style='display: flex; align-items: center; gap: 12px;'>
                    <div style='background: linear-gradient(135deg, #FF3B30, #E20074); width: 38px; height: 38px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 800; color: white; font-size: 1.1rem; box-shadow: 0 4px 10px rgba(255, 59, 48, 0.3);'>
                        {user['username'][0].upper()}
                    </div>
                    <div>
                        <div style='font-weight: 700; color: #ffffff; font-size: 1rem; line-height: 1.2;'>{user['username']}</div>
                        <div style='font-size: 0.75rem; color: #a0aec0; line-height: 1.2; word-break: break-all;'>{user['email']}</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        
        # Credit Tracker
        st.markdown("---")
        st.markdown("### 💳 Subscription & Quota")
        credits = user["credits"]
        st.markdown(f"Credits Remaining: **`{credits}`**")
        
        # Progress bar
        percent = min(max(credits / 100.0, 0.0), 1.0)
        st.progress(percent)
        st.caption("Upgrade/Top-up in the **Billing** tab to get more credits.")

        # Workspace Settings
        st.markdown("---")
        st.markdown("### ⚙️ Workspace")
        tone = st.selectbox(
            "Generation Tone",
            options=list(Tone),
            format_func=lambda t: t.value.capitalize(),
        )

        selected_keys = st.multiselect(
            "Selected Output Formats",
            options=available_keys,
            default=available_keys[:4] if len(available_keys) >= 4 else available_keys,
            format_func=lambda k: next(f.label for f in available_formats if f.key == k),
        )

        st.markdown("---")
        st.metric("Session API cost (est.)", f"${st.session_state.total_cost:.5f}")
        st.metric("Session LLM calls", st.session_state.total_calls)
        st.caption(f"Model: {settings.model_name}")
        
        st.markdown("---")
        if st.button("🚪 Log Out", type="secondary", use_container_width=True):
            st.session_state.user = None
            st.session_state.outputs = {}
            st.session_state.total_cost = 0.0
            st.session_state.total_calls = 0
            st.session_state.source_content = ""
            st.rerun()

    # 4. Main App Navigation Tabs
    st.markdown("<div class='saas-header'>🔁 Repurposer Pro</div>", unsafe_allow_html=True)
    st.caption("Production-grade Multi-Format AI Repurposing SaaS Suite")

    tab_workspace, tab_custom_formats, tab_history, tab_billing = st.tabs(
        ["🚀 Creator Workspace", "➕ Custom Formats", "📜 Generation History", "💳 Billing & Credits"]
    )

    # TAB 1: Creator Workspace
    with tab_workspace:
        col_inputs, col_outputs = st.columns([1, 1])

        with col_inputs:
            st.markdown("### 📤 Content Ingestion")
            input_mode = st.radio("Source Mode", ["Direct Text", "YouTube Video"], horizontal=True, label_visibility="collapsed")
            
            input_type = "text"
            if input_mode == "Direct Text":
                # Text Input
                pass
            else:
                input_type = "youtube"
                # YouTube Input
                col_url, col_lang = st.columns([3, 1])
                with col_url:
                    yt_url = st.text_input(
                        "YouTube Video URL",
                        placeholder="https://www.youtube.com/watch?v=...",
                        key="yt_url_input",
                    )
                with col_lang:
                    yt_lang = st.selectbox(
                        "Preferred Language",
                        options=["en", "hi"],
                        format_func=lambda l: "English (en)" if l == "en" else "Hindi (hi)",
                        key="yt_lang_select",
                    )
                if st.button("Fetch Transcript", type="secondary"):
                    if yt_url.strip():
                        try:
                            with st.spinner("Fetching transcript from YouTube..."):
                                transcript = get_youtube_transcript(yt_url.strip(), language_code=yt_lang)
                            st.session_state.source_content = transcript
                            st.success("YouTube transcript fetched and loaded successfully!")
                        except ValueError as e:
                            st.error(str(e))
                    else:
                        st.warning("Please enter a YouTube URL.")

            # Source content editor
            st.session_state.source_content = st.text_area(
                "Source Content (Edit or paste raw text)",
                value=st.session_state.source_content,
                height=300,
                placeholder="Paste your article/transcript here or fetch from YouTube...",
            )

            # Generate Button
            generate_disabled = not st.session_state.source_content.strip()
            if st.button("Generate Selected Formats", type="primary", disabled=generate_disabled, use_container_width=True):
                selected_formats = [f for f in available_formats if f.key in selected_keys]
                if not selected_formats:
                    st.warning("Please select at least one format in the sidebar.")
                else:
                    needed = len(selected_formats)
                    if user["credits"] < needed:
                        st.error(f"❌ Insufficient credits. You need {needed} credits but only have {user['credits']}. Please top up.")
                    else:
                        success_count = 0
                        for fmt in selected_formats:
                            if generate_one(fmt, st.session_state.source_content, tone, input_type):
                                success_count += 1
                        if success_count > 0:
                            st.success(f"Generated {success_count} formats! Deducted {success_count} credits.")
                            st.rerun()

        with col_outputs:
            st.markdown("### 📥 Generated Outputs")
            if not st.session_state.outputs:
                st.info("Your generated multi-format outputs will appear here.")
            else:
                # Build download payload in Markdown
                export_md = f"# 🔁 Repurposed Content Outputs\nGenerated for user: {user['username']}\n\n"
                for fmt_key, text in st.session_state.outputs.items():
                    fmt = next((f for f in available_formats if f.key == fmt_key), None)
                    label = fmt.label if fmt else fmt_key
                    export_md += f"## 📝 {label}\n\n{text}\n\n---\n\n"

                st.download_button(
                    label="📥 Download All Outputs (.md)",
                    data=export_md,
                    file_name="repurposed_content.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
                st.divider()

                # Render outputs
                for fmt in available_formats:
                    if fmt.key not in st.session_state.outputs:
                        continue
                    with st.container(border=True):
                        c_title, c_btn = st.columns([5, 1])
                        with c_title:
                            st.markdown(f"**{fmt.label}**")
                        with c_btn:
                            if st.button("Regenerate", key=f"workspace_regen_{fmt.key}"):
                                if user["credits"] < 1:
                                    st.error("Insufficient credits.")
                                else:
                                    if generate_one(fmt, st.session_state.source_content, tone, input_type):
                                        st.success("Regenerated!")
                                        st.rerun()

                        st.text_area(
                            label=f"{fmt.label} output text",
                            value=st.session_state.outputs[fmt.key],
                            height=180,
                            key=f"workspace_output_{fmt.key}",
                            label_visibility="collapsed",
                        )

    # TAB 2: Custom Formats Manager
    with tab_custom_formats:
        st.markdown("### ➕ Custom Format Creator")
        st.caption("Design custom repurposing formats using specific target prompts and styles.")
        
        col_new, col_current = st.columns([1, 1])
        with col_new:
            st.markdown("#### Design New Template")
            custom_label = st.text_input("Template Name", placeholder="e.g. Medium Case Study")
            custom_inst = st.text_area(
                "Instructions / Prompt Guidelines",
                placeholder="e.g. Write a 500-word story covering the context, challenge, action, and outcomes.",
                height=150,
            )
            if st.button("Save Format", type="primary", use_container_width=True):
                if custom_label.strip() and custom_inst.strip():
                    system_prompt_template = (
                        f"You are an expert copywriter. Task: {custom_inst.strip()} "
                        "Rules: {tone_line}"
                    )
                    user_prompt_template = "Source content:\n\n{content}"
                    if add_custom_format(user["id"], custom_label.strip(), system_prompt_template, user_prompt_template):
                        st.success(f"Successfully saved and registered format: {custom_label}")
                        st.rerun()
                    else:
                        st.error("Failed to save format. Check for duplicates.")
                else:
                    st.error("Please fill in both fields.")

        with col_current:
            st.markdown("#### Your Saved Formats")
            db_formats = get_user_custom_formats(user["id"])
            if not db_formats:
                st.info("You haven't saved any custom formats yet.")
            else:
                for f in db_formats:
                    with st.container(border=True):
                        col_f_name, col_f_del = st.columns([4, 1])
                        with col_f_name:
                            st.markdown(f"**{f['name']}**")
                        with col_f_del:
                            if st.button("Delete", key=f"del_fmt_{f['id']}", type="secondary"):
                                if delete_custom_format(user["id"], f["id"]):
                                    st.success("Deleted!")
                                    st.rerun()
                        # Extract original description guidelines
                        guidelines = f["system_prompt"].replace("You are an expert copywriter. Task: ", "").replace(" Rules: {tone_line}", "")
                        st.caption(f"**Guidelines:** {guidelines}")

    # TAB 3: Generation History
    with tab_history:
        st.markdown("### 📜 Content Ingestion History")
        st.caption("View, review, and retrieve your past content generations.")
        
        hist = get_user_history(user["id"])
        if not hist:
            st.info("You haven't generated any outputs yet.")
        else:
            # Add Search/Filter box
            search_query = st.text_input("🔍 Search History", placeholder="Search by generated content or format name...")
            
            for item in hist:
                fmt_name = item["format_key"]
                # Match to friendly label
                matched_fmt = next((f for f in available_formats if f.key == item["format_key"]), None)
                label = matched_fmt.label if matched_fmt else item["format_key"]
                
                # Check match query
                if search_query.strip():
                    q = search_query.lower()
                    if q not in label.lower() and q not in item["output_content"].lower() and q not in item["input_content"].lower():
                        continue
                        
                with st.container(border=True):
                    col_h_meta, col_h_date = st.columns([3, 1])
                    with col_h_meta:
                        st.markdown(f"🗂️ Format: **{label}** | Type: `{item['input_type'].upper()}` | API Cost: `${item['cost']:.5f}`")
                    with col_h_date:
                        date_str = item["created_at"][:16].replace("T", " ")
                        st.markdown(f"🕒 *{date_str}*")
                    
                    st.text_area(
                        "Generated text",
                        value=item["output_content"],
                        height=120,
                        key=f"hist_txt_{item['id']}",
                        disabled=True,
                    )
                    
                    # Copy / download individual
                    st.download_button(
                        label="📥 Download Output",
                        data=item["output_content"],
                        file_name=f"repurposed_{item['format_key']}_{item['id']}.txt",
                        mime="text/plain",
                        key=f"dl_hist_{item['id']}",
                    )

    # TAB 4: Billing & Credit Purchases
    with tab_billing:
        st.markdown("### 💳 Subscription & Credit Billing")
        st.caption("Top up your credit quota or upgrade to unlocked features.")
        
        # Credit Balance Card
        st.info(f"Your Current Balance: **{credits} Credits** (1 credit = 1 format generation)")

        st.markdown("#### Choose Your Credit Package")
        col_starter, col_pro, col_agency = st.columns([1, 1, 1])
        
        with col_starter:
            st.markdown(
                """
                <div class='pricing-card'>
                    <h3>Starter Tier</h3>
                    <h2>$9.00</h2>
                    <p><b>50 Credits</b></p>
                    <p>Perfect for solo creators</p>
                    <p>Standard Model Ingestion</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Top Up 50 Credits", key="pay_starter", use_container_width=True):
                if add_credits(user["id"], 50):
                    st.success("Successfully added 50 credits to your balance! (Simulated Checkout)")
                    st.rerun()
                else:
                    st.error("Billing transaction failed.")

        with col_pro:
            st.markdown(
                """
                <div class='pricing-card' style='border-color:#FF4B4B;'>
                    <span class='user-badge'>MOST POPULAR</span>
                    <h3>Professional</h3>
                    <h2>$29.00</h2>
                    <p><b>250 Credits</b></p>
                    <p>Ideal for active publishers</p>
                    <p>Priority API Speeds</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Top Up 250 Credits", key="pay_pro", use_container_width=True):
                if add_credits(user["id"], 250):
                    st.success("Successfully added 250 credits to your balance! (Simulated Checkout)")
                    st.rerun()
                else:
                    st.error("Billing transaction failed.")

        with col_agency:
            st.markdown(
                """
                <div class='pricing-card'>
                    <h3>Agency Bundle</h3>
                    <h2>$79.00</h2>
                    <p><b>800 Credits</b></p>
                    <p>Designed for agencies & teams</p>
                    <p>Dedicated Model Fine-tuning</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Top Up 800 Credits", key="pay_agency", use_container_width=True):
                if add_credits(user["id"], 800):
                    st.success("Successfully added 800 credits to your balance! (Simulated Checkout)")
                    st.rerun()
                else:
                    st.error("Billing transaction failed.")


def render_auth_screen():
    """Render a premium login / registration page for users."""
    st.markdown("<div class='auth-title'>🔁 Repurposer Pro</div>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;'>SaaS platform to convert video and text into viral social posts.</p>", unsafe_allow_html=True)
    
    _, col_center, _ = st.columns([1.2, 1.6, 1.2])
    with col_center:
        # Wrap auth in nice tabs
        tab_login, tab_register = st.tabs(["🔑 Sign In", "📝 Register New Account"])
        
        with tab_login:
            login_user = st.text_input("Username or Email", key="auth_login_user")
            login_pass = st.text_input("Password", type="password", key="auth_login_pass")
            if st.button("Login to Workspace", type="primary", use_container_width=True):
                if login_user.strip() and login_pass.strip():
                    user_data = authenticate_user(login_user, login_pass)
                    if user_data:
                        st.session_state.user = user_data
                        st.success(f"Welcome back, {user_data['username']}!")
                        st.rerun()
                    else:
                        st.error("Invalid username/email or password.")
                else:
                    st.error("Please fill in all fields.")
                    
        with tab_register:
            reg_username = st.text_input("Choose Username", key="auth_reg_user")
            reg_email = st.text_input("Email Address", key="auth_reg_email")
            reg_pass = st.text_input("Password", type="password", key="auth_reg_pass")
            reg_pass_conf = st.text_input("Confirm Password", type="password", key="auth_reg_pass_conf")
            
            if st.button("Create SaaS Account", type="primary", use_container_width=True):
                if reg_pass != reg_pass_conf:
                    st.error("Passwords do not match.")
                elif not reg_username.strip() or not reg_email.strip() or not reg_pass.strip():
                    st.error("Please fill in all required fields.")
                else:
                    success, msg = register_user(reg_username, reg_email, reg_pass)
                    if success:
                        st.success(msg)
                        # Auto login
                        user_data = authenticate_user(reg_username, reg_pass)
                        if user_data:
                            st.session_state.user = user_data
                            st.rerun()
                    else:
                        st.error(msg)


if __name__ == "__main__":
    main()
