# Main application file
# Gym & Fitness Membership Portal with QR Attendance - Streamlit Dashboard

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import datetime
import os
from db_manager import DatabaseManager
from qr_handler import QRHandler

# Page Configuration for modern premium feel
st.set_page_config(
    page_title="Purple Bull Gym | Dashboard",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load gym background base64
bg_base64 = ""
if os.path.exists("gym_bg_b64.txt"):
    try:
        with open("gym_bg_b64.txt", "r") as f:
            bg_base64 = f.read().strip()
    except Exception as e:
        pass

# Custom Premium CSS — Frosted Glass + Gym Background with subtle colors
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700;800&display=swap');

    /* ===== Base Font Selectors (Safe from Layout Containers & Icon Fonts) ===== */
    html, body, .stApp, p, h1, h2, h3, h4, h5, h6, label, input, select, textarea, [data-testid="stWidgetLabel"] {{
        font-family: 'Outfit', sans-serif !important;
    }}

    /* Root gym background - Isolated to .stApp to prevent layout bugs */
    .stApp {{
        background-image: linear-gradient(rgba(10, 10, 25, 0.50), rgba(10, 10, 25, 0.75)), url("data:image/png;base64,{bg_base64}") !important;
        background-size: cover !important;
        background-position: center !important;
        background-repeat: no-repeat !important;
        background-attachment: fixed !important;
        color: #E0DFFF;
    }}

    /* Inner containers transparent to allow root background to show through cleanly */
    [data-testid="stAppViewContainer"], [data-testid="stAppViewBlockContainer"] {{
        background-color: transparent !important;
    }}

    [data-testid="stHeader"] {{
        background-color: rgba(0, 0, 0, 0) !important;
    }}

    /* Prevent content from overflowing or being cut off */
    .block-container {{
        max-width: 100% !important;
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
    }}

    /* ===== Page Titles ===== */
    .main-title {{
        font-family: 'Outfit', sans-serif;
        color: #FFFFFF;
        font-weight: 800;
        font-size: 2rem;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 4px;
        text-shadow: 0 2px 12px rgba(0,0,0,0.8);
    }}

    .main-title span {{
        color: #C1A8FF;
        text-shadow: 0 0 15px rgba(123, 47, 255, 0.4);
    }}

    .subtitle {{
        color: #E0DFFF;
        font-size: 1rem;
        margin-bottom: 28px;
        letter-spacing: 0.3px;
        text-shadow: 0 2px 8px rgba(0,0,0,0.8);
    }}

    /* ===== KPI Metric Cards (Sleek Frosted Glassmorphism) ===== */
    .metric-card {{
        background: rgba(15, 15, 35, 0.75) !important;
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(123, 47, 255, 0.3);
        border-left: 5px solid #7B2FFF !important;
        border-radius: 12px;
        padding: 22px 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.4);
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
        margin-bottom: 20px;
    }}

    .metric-card:hover {{
        transform: translateY(-4px);
        background: rgba(20, 20, 45, 0.85) !important;
        border: 1px solid rgba(123, 47, 255, 0.5);
        border-left: 5px solid #A78BFF !important;
        box-shadow: 0 12px 40px 0 rgba(123, 47, 255, 0.35);
    }}

    .metric-label {{
        font-size: 0.78rem;
        color: #C0BFDD;
        text-transform: uppercase;
        font-weight: 600;
        letter-spacing: 1px;
    }}

    .metric-val {{
        font-size: 2.4rem;
        color: #FFFFFF;
        font-weight: 800;
        margin-top: 6px;
        line-height: 1;
        text-shadow: 0 0 15px rgba(123, 47, 255, 0.6);
    }}

    /* ===== Sidebar (Deep Frosted Glass) ===== */
    [data-testid="stSidebar"] {{
        background: rgba(10, 10, 25, 0.80) !important;
        backdrop-filter: blur(25px);
        -webkit-backdrop-filter: blur(25px);
        border-right: 1px solid rgba(123, 47, 255, 0.2) !important;
    }}

    /* ===== Radio buttons in sidebar ===== */
    [data-testid="stSidebar"] [role="radiogroup"] label {{
        color: #FFFFFF !important;
        font-weight: 600;
        text-shadow: 0 1px 4px rgba(0,0,0,0.5);
    }}

    /* ===== Dividers ===== */
    hr {{
        border-color: rgba(123, 47, 255, 0.25) !important;
    }}

    /* ===== Streamlit data tables (Frosted Glass) ===== */
    [data-testid="stDataFrame"] {{
        background-color: rgba(15, 15, 35, 0.75) !important;
        border: 1px solid rgba(123, 47, 255, 0.25);
        border-radius: 10px;
        overflow: hidden;
        backdrop-filter: blur(12px);
    }}

    /* ===== Input / Select / Text area (Deep Frosted) ===== */
    [data-baseweb="input"] input,
    [data-baseweb="select"] div,
    [data-baseweb="textarea"] textarea {{
        background-color: rgba(15, 15, 35, 0.80) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(123, 47, 255, 0.3) !important;
        backdrop-filter: blur(10px);
        border-radius: 8px;
    }}

    /* Ensure widget label texts are fully bold and pure white */
    label, [data-testid="stWidgetLabel"] p {{
        color: #FFFFFF !important;
        font-weight: 700 !important;
        text-shadow: 0 1px 3px rgba(0,0,0,0.6);
    }}

    /* Popover dropdown list color override for select-box items */
    div[role="listbox"] ul, div[role="listbox"] li, [data-baseweb="popover"] ul, [data-baseweb="popover"] li {{
        background-color: #0F0F23 !important;
        color: #FFFFFF !important;
    }}
    div[role="listbox"] li:hover, [data-baseweb="popover"] li:hover {{
        background-color: #7B2FFF !important;
        color: #FFFFFF !important;
    }}

    /* ===== Buttons (Frosted Gradient Glow) ===== */
    .stButton > button,
    .stDownloadButton > button,
    .stFormSubmitButton > button {{
        background: linear-gradient(135deg, rgba(123, 47, 255, 0.7) 0%, rgba(91, 31, 201, 0.7) 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(123, 47, 255, 0.4) !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        letter-spacing: 0.5px !important;
        padding: 10px 20px !important;
        transition: all 0.3s ease !important;
        backdrop-filter: blur(8px);
        box-shadow: 0 4px 15px rgba(123, 47, 255, 0.3) !important;
    }}

    .stButton > button:hover,
    .stDownloadButton > button:hover,
    .stFormSubmitButton > button:hover {{
        transform: translateY(-2px) !important;
        background: linear-gradient(135deg, rgba(123, 47, 255, 0.9) 0%, rgba(91, 31, 201, 0.9) 100%) !important;
        border-color: rgba(123, 47, 255, 0.6) !important;
        box-shadow: 0 8px 25px rgba(123, 47, 255, 0.5) !important;
    }}

    /* ===== Tab styling (Frosted list) ===== */
    [data-baseweb="tab-list"] {{
        background-color: rgba(15, 15, 35, 0.6) !important;
        border-radius: 10px;
        padding: 4px;
        border: 1px solid rgba(123, 47, 255, 0.25);
        backdrop-filter: blur(12px);
    }}

    [data-baseweb="tab"] {{
        color: #C0BFDD !important;
        font-weight: 600;
    }}

    [aria-selected="true"][data-baseweb="tab"] {{
        background-color: rgba(123, 47, 255, 0.75) !important;
        color: #FFFFFF !important;
        border-radius: 8px !important;
        box-shadow: 0 4px 12px rgba(123, 47, 255, 0.4) !important;
    }}

    /* ===== Success Check-In Banner (Frosted Glassmorphic) ===== */
    .success-banner {{
        background: linear-gradient(90deg, rgba(35, 16, 83, 0.75) 0%, rgba(22, 13, 51, 0.75) 100%);
        border: 1px solid rgba(123, 47, 255, 0.4);
        border-left: 5px solid #7B2FFF;
        border-radius: 10px;
        padding: 22px;
        color: #FFFFFF;
        margin-bottom: 20px;
        backdrop-filter: blur(16px);
        box-shadow: 0 8px 32px rgba(123, 47, 255, 0.35);
    }}

    .success-banner h3 {{
        color: #FFFFFF !important;
        margin-top: 0;
        font-size: 1.2rem;
        font-weight: 700;
        text-shadow: 0 0 10px rgba(123, 47, 255, 0.6);
    }}
</style>>
""", unsafe_allow_html=True)

# ----------------- Database Init -----------------
@st.cache_resource
def get_db():
    return DatabaseManager()

try:
    db = get_db()
except Exception as e:
    st.error(f"Failed to connect to MySQL database: {e}")
    st.info("Please verify your MySQL server is running and config.py credentials are correct.")
    st.stop()

# ----------------- Sidebar Navigation -----------------
st.sidebar.markdown("""
<div style='text-align:center; padding: 18px 0 8px 0;'>
    <div style='display:inline-block; background:linear-gradient(135deg,#7B2FFF,#5B1FC9); border-radius:50%; width:54px; height:54px; line-height:54px; font-size:1.6rem; margin-bottom:8px;'>💜</div>
    <div style='font-size:1.25rem; font-weight:800; color:#FFFFFF; letter-spacing:2px; text-transform:uppercase;'>PURPLE BULL</div>
    <div style='font-size:0.8rem; color:#8B89AA; letter-spacing:1px; margin-top:2px;'>GYM ADMIN PORTAL</div>
</div>
""", unsafe_allow_html=True)
st.sidebar.markdown("---")

nav_choice = st.sidebar.radio(
    "Navigation Menu",
    ["📊 Dashboard Analytics", "👥 Member Directory", "⚡ QR Check-In Desk", "💼 Plans & Trainers"],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.markdown("<p style='font-size:0.75rem; color: #3A3560; text-align: center;'>Purple Bull Gym QR Portal v1.0<br>© 2026 PBG Technologies</p>", unsafe_allow_html=True)

# Helper function to render custom KPI card
def render_kpi(label, value):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-val">{value}</div>
    </div>
    """, unsafe_allow_html=True)

# ----------------- PAGE 1: DASHBOARD ANALYTICS -----------------
if nav_choice == "📊 Dashboard Analytics":
    st.markdown("<h1 class='main-title'>DASHBOARD <span>ANALYTICS</span></h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Real-time membership metrics and check-in distributions</p>", unsafe_allow_html=True)
    
    stats = db.get_summary_stats()
    
    # Render KPI Cards in columns
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi("Active / Total Members", f"{stats['active_members']} / {stats['total_members']}")
    with col2:
        render_kpi("Today's Check-Ins", stats['today_checkins'])
    with col3:
        render_kpi("Active Subscription Plans", stats['total_plans'])
    with col4:
        render_kpi("Certified Trainers", stats['total_trainers'])
        
    st.markdown("---")
    
    # Visual Analytics Section
    col_chart1, col_chart2 = st.columns(2)
    
    # Transparent matplotlib style helper for glassmorphism feel
    def set_chart_dark_theme(ax, fig):
        fig.patch.set_alpha(0.0)
        ax.patch.set_alpha(0.0)
        ax.spines['bottom'].set_color('#7B2FFF4C')
        ax.spines['top'].set_color('none')
        ax.spines['right'].set_color('none')
        ax.spines['left'].set_color('#7B2FFF4C')
        ax.tick_params(colors='#A5A3C7')
        ax.yaxis.label.set_color('#A5A3C7')
        ax.xaxis.label.set_color('#A5A3C7')
        ax.title.set_color('#C1A8FF')

    with col_chart1:
        st.markdown("### 📈 Attendance Trend (Last 7 Days)")
        trend_data = db.get_attendance_over_time()

        if trend_data:
            df_trend = pd.DataFrame(trend_data)
            df_trend['date'] = pd.to_datetime(df_trend['date']).dt.strftime('%b %d')

            fig, ax = plt.subplots(figsize=(6, 3.5))
            ax.plot(df_trend['date'], df_trend['count'], marker='o', color='#7B2FFF', linewidth=2.5, markersize=8)
            ax.fill_between(df_trend['date'], df_trend['count'], color='#7B2FFF', alpha=0.18)
            ax.set_ylabel("Check-In Count")
            ax.grid(True, linestyle='--', color='#7B2FFF26', alpha=0.6)
            set_chart_dark_theme(ax, fig)
            st.pyplot(fig)
        else:
            st.info("No attendance logged in the last 7 days yet.")
            
    with col_chart2:
        st.markdown("### 🍩 Membership Plan Distribution")
        plan_dist = db.get_plan_distribution()
        
        if plan_dist:
            df_plan = pd.DataFrame(plan_dist)
            
            fig, ax = plt.subplots(figsize=(6, 3.5))
            colors = ['#7B2FFF', '#5B1FC9', '#3D1B9D', '#271066']
            wedges, texts, autotexts = ax.pie(
                df_plan['member_count'],
                labels=df_plan['plan_name'],
                autopct='%1.0f%%',
                startangle=90,
                colors=colors[:len(df_plan)],
                wedgeprops=dict(width=0.42, edgecolor='#7B2FFF33')
            )
            for t in texts:
                t.set_color('#A5A3C7')
            for at in autotexts:
                at.set_color('#FFFFFF')
                at.set_weight('bold')

            fig.patch.set_alpha(0.0)
            ax.patch.set_alpha(0.0)
            ax.title.set_color('#C1A8FF')
            st.pyplot(fig)
        else:
            st.info("No plan enrollment data available.")

    st.markdown("---")

    # Attendance Peak Hours Graph
    st.markdown("### 🕒 Peak Check-In Hours (Distribution)")
    hour_data = db.get_hourly_attendance()
    if hour_data:
        df_hour = pd.DataFrame(hour_data)
        full_hours = pd.DataFrame({'hour': range(6, 23)})
        df_hour = pd.merge(full_hours, df_hour, on='hour', how='left').fillna(0)
        df_hour['hour_label'] = df_hour['hour'].apply(lambda h: h.item() if hasattr(h, 'item') else h).apply(lambda h: f"{int(h):02d}:00")

        fig, ax = plt.subplots(figsize=(12, 3))
        ax.bar(df_hour['hour_label'], df_hour['count'], color='#7B2FFF33', edgecolor='#7B2FFFCC', width=0.65)
        ax.set_ylabel("Check-In Count")
        ax.set_xlabel("Time of Day")
        set_chart_dark_theme(ax, fig)
        st.pyplot(fig)
    else:
        st.info("Log some attendance to view the peak hours chart!")

# ----------------- PAGE 2: MEMBER DIRECTORY -----------------
elif nav_choice == "👥 Member Directory":
    st.markdown("<h1 class='main-title'>MEMBER <span>DIRECTORY</span></h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Register, edit, view profile card and download Member Pass</p>", unsafe_allow_html=True)
    
    # Create Tabs for Directory view and Register member form
    dir_tab, reg_tab = st.tabs(["🔍 View & Manage Members", "➕ Register New Member"])
    
    # Database dependency dropdown list fetching
    plans_list = db.get_plans()
    trainers_list = db.get_trainers()
    
    plans_dict = {p['plan_name']: p['plan_id'] for p in plans_list}
    trainers_dict = {t['name']: t['trainer_id'] for t in trainers_list}
    trainers_dict["None (Self Workout)"] = None
    
    # TAB 1: VIEW & MANAGE MEMBERS
    with dir_tab:
        col_search, col_spacer = st.columns([2, 2])
        with col_search:
            search_q = st.text_input("Search member by Name, Email or Phone", placeholder="Type name, email or phone...")
            
        members_data = db.get_members(search_q)
        
        if members_data:
            df_members = pd.DataFrame(members_data)
            
            # Add trainer column and select relevant columns for clear grid
            df_display = df_members[[
                'member_id', 'name', 'email', 'phone', 'join_date', 'plan_name', 'trainer_name', 'status'
            ]].copy()
            df_display['trainer_name'] = df_display['trainer_name'].fillna('Self Workout')
            df_display = df_display.rename(columns={
                'member_id': 'ID', 'name': 'Name', 'email': 'Email', 'phone': 'Phone',
                'join_date': 'Join Date', 'plan_name': 'Active Plan',
                'trainer_name': 'Trainer', 'status': 'Status'
            })
            
            st.dataframe(df_display, use_container_width=True, hide_index=True)
            
            st.markdown("### 💳 Select Member to View Profile & Pass")

            # ── Session-state fix: lock in member_id so form submit doesn't reset it ──
            member_id_options = df_members['member_id'].tolist()
            if 'selected_member_id' not in st.session_state or st.session_state['selected_member_id'] not in member_id_options:
                st.session_state['selected_member_id'] = member_id_options[0]

            def _on_member_change():
                st.session_state['selected_member_id'] = st.session_state['_member_selectbox']

            st.selectbox(
                "Choose member to manage",
                options=member_id_options,
                format_func=lambda mid: f"ID: {mid:04d} - {df_members[df_members['member_id'] == mid]['name'].values[0]}",
                key='_member_selectbox',
                index=member_id_options.index(st.session_state['selected_member_id']),
                on_change=_on_member_change
            )
            selected_member_id = st.session_state['selected_member_id']

            if selected_member_id:
                m_details = db.get_member_by_id(selected_member_id)
                
                col_prof, col_badge = st.columns([3, 2])
                
                with col_prof:
                    st.markdown("#### 👤 Member Profile Details")
                    
                    # Profile form / edit details — form key includes member_id to re-mount on member change
                    with st.form(key=f"edit_member_{selected_member_id}"):
                        # Hidden field: embed the member_id so it cannot drift on rerun
                        st.session_state[f'_form_mid_{selected_member_id}'] = selected_member_id

                        edit_name = st.text_input("Name", value=m_details['name'])
                        edit_email = st.text_input("Email", value=m_details['email'])
                        edit_phone = st.text_input("Phone", value=m_details['phone'] or "")
                        
                        p_index = 0
                        plan_names = list(plans_dict.keys())
                        if m_details['plan_name'] in plan_names:
                            p_index = plan_names.index(m_details['plan_name'])
                        edit_plan = st.selectbox("Membership Plan", options=plan_names, index=p_index)
                        
                        trainer_names = list(trainers_dict.keys())
                        t_index = len(trainer_names) - 1  # default to 'None (Self Workout)'
                        current_trainer = m_details.get('trainer_name') or 'None (Self Workout)'
                        if current_trainer in trainer_names:
                            t_index = trainer_names.index(current_trainer)
                        edit_trainer = st.selectbox("Personal Trainer", options=trainer_names, index=t_index)
                        
                        edit_status = st.selectbox("Account Status", options=["Active", "Inactive"], index=0 if m_details['status'] == "Active" else 1)
                        
                        col_sub, col_del = st.columns(2)
                        with col_sub:
                            save_btn = st.form_submit_button("💾 Save Profile Changes", use_container_width=True)
                        with col_del:
                            del_btn = st.form_submit_button("🗑️ Delete Member", use_container_width=True)
                    
                    # Use the locked session-state member_id for the actual DB call
                    _safe_mid = st.session_state['selected_member_id']
                    if save_btn:
                        try:
                            db.update_member(
                                _safe_mid,
                                edit_name,
                                edit_email,
                                edit_phone,
                                plans_dict[edit_plan],
                                trainers_dict[edit_trainer],
                                edit_status
                            )
                            st.success(f"✅ Profile updated for '{edit_name}' successfully!")
                            st.rerun()
                        except Exception as ex:
                            st.error(f"Error updating member profile: {ex}")

                    if del_btn:
                        if db.delete_member(_safe_mid):
                            # Clear the session state so the selectbox resets cleanly
                            if 'selected_member_id' in st.session_state:
                                del st.session_state['selected_member_id']
                            st.success(f"Member '{m_details['name']}' has been permanently deleted.")
                            st.rerun()
                            
                with col_badge:
                    st.markdown("#### 🎫 Member Check-In Pass")
                    badge_bytes = QRHandler.generate_member_badge(m_details['member_id'], m_details['name'])
                    st.image(badge_bytes, caption="Printable Badge (Contains QR Code)", width=280)

                    st.download_button(
                        label="📥 Download Member Pass",
                        data=badge_bytes,
                        file_name=f"PurpleBull_Badge_PB-{m_details['member_id']:04d}.png",
                        mime="image/png",
                        use_container_width=True
                    )
        else:
            st.warning("No members registered yet or search query matches no records.")
            
    # TAB 2: REGISTER NEW MEMBER
    with reg_tab:
        st.markdown("### 📋 Member Registration Form")
        with st.form(key="register_member_form", clear_on_submit=True):
            reg_name = st.text_input("Full Name *", placeholder="Enter first and last name")
            reg_email = st.text_input("Email Address *", placeholder="e.g. member@gmail.com")
            reg_phone = st.text_input("Phone Number", placeholder="e.g. 555-1234")
            
            reg_plan = st.selectbox("Select Subscription Plan *", options=list(plans_dict.keys()))
            reg_trainer = st.selectbox("Assign Personal Trainer", options=list(trainers_dict.keys()))
            
            reg_date = st.date_input("Registration Date", datetime.date.today())
            
            st.markdown("<p style='color: #8E8E9F; font-size: 0.8rem;'>* fields are mandatory.</p>", unsafe_allow_html=True)
            submit_reg = st.form_submit_button("🚀 Add Member & Generate Badge", use_container_width=True)
            
        if submit_reg:
            if not reg_name or not reg_email:
                st.error("Name and Email are mandatory!")
            else:
                try:
                    success, new_id = db.add_member(
                        reg_name, 
                        reg_email, 
                        reg_phone, 
                        plans_dict[reg_plan], 
                        trainers_dict[reg_trainer], 
                        reg_date
                    )
                    if success:
                        st.success(f"Member registered! Welcome to Purple Bull Gym — ID: PB-{new_id:04d}")
                        badge_b = QRHandler.generate_member_badge(new_id, reg_name)

                        col_text, col_qr = st.columns(2)
                        with col_text:
                            st.info("💡 Download the badge and hand it to the member. They can show it at the QR check-in desk each visit!")
                            st.download_button(
                                label="📥 Download Member Pass",
                                data=badge_b,
                                file_name=f"PurpleBull_Badge_PB-{new_id:04d}.png",
                                mime="image/png"
                            )
                        with col_qr:
                            st.image(badge_b, width=280)
                except Exception as ex:
                    st.error(f"Failed to register member. The email address might already exist in our database.")
                    st.info(f"Technical error: {ex}")

# ----------------- PAGE 3: QR CHECK-IN DESK -----------------
elif nav_choice == "⚡ QR Check-In Desk":
    st.markdown("<h1 class='main-title'>QR CHECK-IN <span>DESK</span></h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Instantly scan or upload member badges to log attendance</p>", unsafe_allow_html=True)
    
    col_scan, col_logs = st.columns([1, 1])
    
    with col_scan:
        st.markdown("### 📸 Scan / Validate Member Badge")
        
        # QR Code Input Options
        qr_input_method = st.radio("Choose Scanner Input", ["Upload Member Badge Image", "Take a Photo with Camera"])
        
        scanned_member_id = None
        
        if qr_input_method == "Upload Member Badge Image":
            uploaded_file = st.file_uploader("Upload a Member Badge (PNG/JPEG)", type=["png", "jpg", "jpeg"])
            if uploaded_file is not None:
                img_bytes = uploaded_file.read()
                success, m_id, err_msg = QRHandler.decode_qr_image(img_bytes)
                if success:
                    scanned_member_id = m_id
                else:
                    st.error(err_msg)
                    
        elif qr_input_method == "Take a Photo with Camera":
            st.info("Point your Member Pass QR Code directly at the camera and take a snap!")
            camera_img = st.camera_input("Capture member badge QR code")
            if camera_img is not None:
                img_bytes = camera_img.read()
                success, m_id, err_msg = QRHandler.decode_qr_image(img_bytes)
                if success:
                    scanned_member_id = m_id
                else:
                    st.error(err_msg)
                    
        # Log attendance if a member ID was parsed
        if scanned_member_id is not None:
            chk_success, msg, m_info = db.check_in_member(scanned_member_id)
            
            if chk_success:
                st.markdown(f"""
                <div class="success-banner">
                    <h3>{msg}</h3>
                    <p style="margin-bottom:5px;"><b>Member:</b> {m_info['name']} &nbsp;|&nbsp; ID: PB-{m_info['member_id']:04d}</p>
                    <p style="margin-bottom:5px;"><b>Subscription Plan:</b> {m_info['plan_name']} &nbsp;&mdash;&nbsp; ${m_info['price']} / month</p>
                    <p style="margin-bottom:0px;"><b>Trainer:</b> {m_info['trainer_name'] or 'Self-Workout (No Trainer)'}</p>
                </div>
                """, unsafe_allow_html=True)
                st.balloons()
            else:
                st.error(msg)
                if m_info:
                    st.info(f"Member Details: {m_info['name']} is currently set to INACTIVE. To reactivate, edit their profile in the Member Directory.")
                    
    with col_logs:
        st.markdown("### 📋 Today's Recent Check-Ins")
        recent_logs = db.get_recent_attendance(15)
        
        if recent_logs:
            df_logs = pd.DataFrame(recent_logs)
            # Formatting Date/Time display beautifully
            df_logs['check_in_time'] = pd.to_datetime(df_logs['check_in_time']).dt.strftime('%I:%M %p')
            df_logs['member_id'] = df_logs['member_id'].apply(lambda x: f"PB-{x:04d}")
            
            df_logs_display = df_logs.rename(columns={
                'member_id': 'Member ID',
                'member_name': 'Member Name',
                'plan_name': 'Plan Type',
                'check_in_time': 'Check-In Time'
            })[['Check-In Time', 'Member ID', 'Member Name', 'Plan Type']]
            
            st.dataframe(df_logs_display, use_container_width=True, hide_index=True)
        else:
            st.info("No attendance logged yet for today. Ready for check-ins!")

# ----------------- PAGE 4: PLANS & TRAINERS -----------------
elif nav_choice == "💼 Plans & Trainers":
    st.markdown("<h1 class='main-title'>PLANS & <span>TRAINERS</span></h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Manage membership packages and the Purple Bull professional coaching team</p>", unsafe_allow_html=True)
    
    plan_tab, trainer_tab = st.tabs(["💳 Gym Subscription Plans", "💪 Fitness Training Staff"])
    
    # TABS 1: GYM PLANS
    with plan_tab:
        col_list, col_add = st.columns([3, 2])
        
        with col_list:
            st.markdown("### Current Active Plans")
            plans = db.get_plans()
            if plans:
                df_p = pd.DataFrame(plans)
                df_p_display = df_p.rename(columns={
                    'plan_id': 'Plan ID', 'plan_name': 'Plan Name', 
                    'duration_months': 'Duration (Months)', 'price': 'Price ($)', 'description': 'Features Description'
                })
                st.dataframe(df_p_display, use_container_width=True, hide_index=True)
            else:
                st.warning("No membership plans configured.")
                
        with col_add:
            st.markdown("### Add New Plan Offer")
            with st.form("add_plan_form", clear_on_submit=True):
                p_name = st.text_input("Plan Name", placeholder="e.g. Weekend Warrior, Couple Basic")
                p_duration = st.number_input("Duration (in Months)", min_value=1, max_value=36, value=1)
                p_price = st.number_input("Price ($)", min_value=0.0, max_value=5000.0, value=29.99, step=5.0)
                p_desc = st.text_area("Features Description", placeholder="e.g. Free spa access, pool access on weekends")
                
                sub_plan = st.form_submit_button("🚀 Launch Membership Plan", use_container_width=True)
                
            if sub_plan:
                if not p_name:
                    st.error("Plan Name is required!")
                else:
                    try:
                        if db.add_plan(p_name, p_duration, p_price, p_desc):
                            st.success(f"Membership plan '{p_name}' launched successfully!")
                            st.rerun()
                    except Exception as e:
                        st.error(f"Failed to add plan. Name might be a duplicate: {e}")
                        
    # TABS 2: TRAINING STAFF
    with trainer_tab:
        col_tlist, col_tadd = st.columns([3, 2])

        with col_tlist:
            st.markdown("### 💪 Purple Bull Coaches")
            trainers = db.get_trainers()
            if trainers:
                df_t = pd.DataFrame(trainers)
                df_t_display = df_t.rename(columns={
                    'trainer_id': 'Trainer ID', 'name': 'Name',
                    'email': 'Email', 'phone': 'Phone Number', 'specialty': 'Coach Specialization'
                })
                st.dataframe(df_t_display, use_container_width=True, hide_index=True)
            else:
                st.warning("No trainers hired yet.")
                
        with col_tadd:
            st.markdown("### Hire New Trainer")
            with st.form("hire_trainer_form", clear_on_submit=True):
                t_name = st.text_input("Full Name", placeholder="Coach name")
                t_email = st.text_input("Email", placeholder="e.g. coach@fitlife.com")
                t_phone = st.text_input("Phone Number", placeholder="e.g. 555-9090")
                t_spec = st.text_input("Specialization", placeholder="e.g. Cardio / Yoga / Powerlifting")
                
                sub_trainer = st.form_submit_button("💪 Recruit Fitness Coach", use_container_width=True)
                
            if sub_trainer:
                if not t_name:
                    st.error("Trainer name is required!")
                else:
                    try:
                        if db.add_trainer(t_name, t_email, t_phone, t_spec):
                            st.success(f"Recruited Coach '{t_name}' successfully!")
                            st.rerun()
                    except Exception as e:
                        st.error(f"Failed to hire trainer: {e}")
