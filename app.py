import streamlit as st
from supabase import create_client, Client
from fpdf import FPDF
import os

# --- PAGE CONFIG ---
st.set_page_config(page_title="The Better Life — Relationship Assessments", page_icon="💛", layout="wide")

# --- BRAND STYLING (Crimson #7A1C1C & Gold #B59436) ---
st.markdown("""
    <style>
    .main-header { color: #7A1C1C; font-family: 'Georgia', serif; margin-bottom: 0; }
    .sub-header { color: #B59436; font-family: 'Georgia', serif; font-style: italic; }
    .gold-divider { border-top: 2px solid #B59436; margin: 10px 0 20px 0; }
    .partner-banner { background-color: #7A1C1C; color: white; padding: 10px 15px; border-radius: 6px; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# --- SUPABASE CONNECTION ---
@st.cache_resource
def init_supabase() -> Client:
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

try:
    supabase = init_supabase()
except Exception:
    st.error("⚠️ Missing Supabase credentials. Add SUPABASE_URL and SUPABASE_KEY in Secrets.")
    st.stop()

# --- SCORING FORMULAS ---
def calculate_love_personality(q):
    return {
        "Words of affirmation": q[1] + (6 - q[2]),
        "Quality time": q[3] + (6 - q[4]),
        "Acts of service": q[5] + (6 - q[6]),
        "Receiving gifts": q[7] + (6 - q[8]),
        "Physical touch": q[9] + (6 - q[10]),
        "Explorer": q[11] + (6 - q[12]),
        "Builder": q[13] + (6 - q[14]),
        "Director": q[15] + (6 - q[16]),
        "Negotiator": q[17] + (6 - q[18]),
    }

def calculate_communication(q):
    constructive = q[1] + q[2] + q[3] + q[4]
    negative = q[5] + q[6] + q[7] + q[8]
    avoidant = q[9] + q[10] + q[12]
    pressuring = q[11]
    overall = constructive + sum((6 - q[i]) for i in range(5, 13))
    return {
        "overall": overall,
        "constructive": constructive,
        "negative": negative,
        "avoidant": avoidant,
        "pressuring": pressuring
    }

# --- HELPER: DRAW COLORED BAR IN PDF ---
def draw_pdf_bar(pdf, label, score, max_score, level_text):
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(40, 40, 40)
    pdf.cell(55, 7, label)
    
    x, y = pdf.get_x(), pdf.get_y() + 2
    bar_w, bar_h = 75, 3.5
    pdf.set_fill_color(225, 225, 225)
    pdf.rect(x, y, bar_w, bar_h, "F")
    
    ratio = score / max_score
    if ratio >= 0.8:
        pdf.set_fill_color(122, 28, 28)   # Crimson (Strong)
    elif ratio >= 0.5:
        pdf.set_fill_color(181, 148, 54)  # Gold (Moderate)
    else:
        pdf.set_fill_color(142, 155, 174) # Muted Slate (Lower)
        
    pdf.rect(x, y, bar_w * ratio, bar_h, "F")
    
    pdf.set_x(x + bar_w + 5)
    pdf.cell(20, 7, f"{score} / {max_score}")
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 7, level_text, ln=True)

# --- PDF GENERATORS ---
def generate_love_pdf(client, rec):
    pdf = FPDF()
    pdf.add_page()
    if os.path.exists("logo.png"):
        pdf.image("logo.png", x=10, y=10, w=24)
        pdf.set_xy(38, 12)
    
    pdf.set_font("Times", "B", 18)
    pdf.set_text_color(122, 28, 28)
    pdf.cell(0, 8, "Personal Relationship & Personality Report", ln=True)
    if os.path.exists("logo.png"):
        pdf.set_x(38)
    pdf.set_font("Times", "I", 11)
    pdf.set_text_color(181, 148, 54)
    pdf.cell(0, 6, "The Love & Personality Profile - Client Summary", ln=True)
    pdf.ln(8)
    
    pdf.set_draw_color(181, 148, 54)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    
    pdf.set_fill_color(250, 248, 245)
    pdf.set_text_color(40, 40, 40)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 10, f"  Prepared for: {client['full_name']}    Age: {client.get('age', 'N/A')}    Assessment Date: {rec['assessment_date']}", border=1, ln=True, fill=True)
    pdf.ln(6)
    
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(122, 28, 28)
    pdf.cell(0, 8, "PART 1 - HOW YOU EXPERIENCE LOVE", ln=True)
    love_items = [
        ("Physical touch", rec["physical_touch"]),
        ("Words of affirmation", rec["words_of_affirmation"]),
        ("Acts of service", rec["acts_of_service"]),
        ("Quality time", rec["quality_time"]),
        ("Receiving gifts", rec["receiving_gifts"]),
    ]
    for name, val in sorted(love_items, key=lambda x: x[1], reverse=True):
        lvl = "Strong preference" if val >= 8 else ("Moderate preference" if val >= 5 else "Lower preference")
        draw_pdf_bar(pdf, name, val, 10, lvl)
    pdf.ln(6)
    
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(122, 28, 28)
    pdf.cell(0, 8, "PART 2 - YOUR PERSONALITY & MOTIVATIONS", ln=True)
    pers_items = [
        ("Negotiator", rec["negotiator"]),
        ("Explorer", rec["explorer"]),
        ("Builder", rec["builder"]),
        ("Director", rec["director"]),
    ]
    for name, val in sorted(pers_items, key=lambda x: x[1], reverse=True):
        lvl = "Strong tendency" if val >= 8 else ("Moderate tendency" if val >= 5 else "Lower tendency")
        draw_pdf_bar(pdf, name, val, 10, lvl)
    pdf.ln(8)
    
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(110, 110, 110)
    pdf.multi_cell(0, 4, "Important Interpretation Note: This is an exploratory self-assessment, not a clinical or diagnostic psychological instrument. Scores describe self-reported preferences, not fixed identities.")
    return bytes(pdf.output())

def generate_comm_pdf(client, rec):
    pdf = FPDF()
    pdf.add_page()
    if os.path.exists("logo.png"):
        pdf.image("logo.png", x=10, y=10, w=24)
        pdf.set_xy(38, 12)
        
    pdf.set_font("Times", "B", 18)
    pdf.set_text_color(122, 28, 28)
    pdf.cell(0, 8, "Your Relationship Communication Profile", ln=True)
    if os.path.exists("logo.png"):
        pdf.set_x(38)
    pdf.set_font("Times", "I", 11)
    pdf.set_text_color(181, 148, 54)
    pdf.cell(0, 6, "Personal Feedback & Reflection Guide", ln=True)
    pdf.ln(8)
    
    pdf.set_fill_color(250, 248, 245)
    pdf.set_text_color(40, 40, 40)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 10, f"  Prepared for: {client['full_name']}  |  Partner: {client.get('partner_name', 'N/A')}  |  Date: {rec['assessment_date']}", border=1, ln=True, fill=True)
    pdf.ln(6)
    
    overall = rec["overall_score"]
    if overall >= 49: interp = "High communication quality"
    elif overall >= 37: interp = "Generally healthy communication; some areas need attention"
    elif overall >= 25: interp = "Communication difficulties requiring improvement"
    else: interp = "Significant communication difficulties"
    
    pdf.set_fill_color(122, 28, 28)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 12, f"  OVERALL SCORE: {overall} / 60 - {interp}", ln=True, fill=True)
    pdf.ln(6)
    
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(122, 28, 28)
    pdf.cell(0, 8, "YOUR FOUR COMMUNICATION STYLES", ln=True)
    draw_pdf_bar(pdf, "1. Constructive", rec["constructive_score"], 20, "Higher is better")
    draw_pdf_bar(pdf, "2. Negative/Escalating", rec["negative_score"], 20, "Lower is healthier")
    draw_pdf_bar(pdf, "3. Avoidant/Withdrawing", rec["avoidant_score"], 15, "Lower is healthier")
    draw_pdf_bar(pdf, "4. Pressuring/Demanding", rec["pressuring_score"], 5, "Lower is healthier")
    return bytes(pdf.output())

# --- HEADER WITH LOGO ---
head_col1, head_col2 = st.columns([1, 6])
with head_col1:
    if os.path.exists("logo.png"):
        st.image("logo.png", width=95)
with head_col2:
    st.markdown("<h1 class='main-header'>The Better Life</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>Relationship & Personal Growth Assessment Platform</p>", unsafe_allow_html=True)
st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

# --- PORTAL SWITCHER ---
mode = st.sidebar.radio("Navigation", ["Client Assessment Portal", "Facilitator Admin Dashboard"])

# ==========================================
# PORTAL 1: CLIENT ASSESSMENT PORTAL
# ==========================================
if mode == "Client Assessment Portal":
    url_code = st.query_params.get("couple", "")
    
    with st.container():
        st.subheader("Step 1: Your Details")
        c1, c2 = st.columns(2)
        full_name = c1.text_input("Your Full Name *")
        age = c2.number_input("Your Age", min_value=18, max_value=100, value=30)
        partner_name = c1.text_input("Partner's Full Name")
        couple_code = c2.text_input("Couple Reference Code", value=url_code)

    choice = st.selectbox("Step 2: Select Assessment", [
        "The Love & Personality Profile (18 Questions)",
        "Couple Communication Quality & Style (12 Questions)"
    ])

    if choice == "The Love & Personality Profile (18 Questions)":
        st.caption("Rate from 1 (Strongly Disagree) to 5 (Strongly Agree) based on the past 6-12 months.")
        questions_lp = [
            "1. Verbal appreciation and sincere encouragement make me feel especially valued.",
            "2. I generally feel loved even when appreciation is shown without words.",
            "3. Having someone's undivided attention is one of the strongest ways I experience affection.",
            "4. I feel equally connected when someone is occupied with other things but remains physically nearby.",
            "5. Practical help and someone voluntarily sharing responsibilities make me feel cared for.",
            "6. I do not particularly associate practical assistance with feeling loved.",
            "7. Thoughtful, meaningful gifts make me feel remembered and appreciated.",
            "8. Receiving presents is relatively unimportant to me, even when they are thoughtful.",
            "9. Appropriate, mutually welcome physical affection is important to my sense of closeness.",
            "10. I feel emotionally close without needing much physical affection.",
