import streamlit as st
from supabase import create_client, Client
import os
from questions import QUESTIONS_LP, QUESTIONS_COMM, calculate_love_personality, calculate_communication
from reports import generate_love_pdf, generate_comm_pdf

st.set_page_config(page_title="The Better Life", page_icon="💛", layout="wide")

st.markdown("""
    <style>
    .main-header { color: #7A1C1C; font-family: 'Georgia', serif; margin-bottom: 0; }
    .sub-header { color: #B59436; font-family: 'Georgia', serif; font-style: italic; }
    .gold-divider { border-top: 2px solid #B59436; margin: 10px 0 20px 0; }
    .partner-banner { background-color: #7A1C1C; color: white; padding: 10px 15px; border-radius: 6px; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

@st.cache_resource
def init_supabase() -> Client:
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

try:
    supabase = init_supabase()
except Exception:
    st.error("Missing Supabase credentials in Secrets.")
    st.stop()

head_col1, head_col2 = st.columns([1, 6])
with head_col1:
    if os.path.exists("logo.png"):
        st.image("logo.png", width=95)
with head_col2:
    st.markdown("<h1 class='main-header'>The Better Life</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>Relationship & Personal Growth Assessment Platform</p>", unsafe_allow_html=True)
st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

mode = st.sidebar.radio("Navigation", ["Client Assessment Portal", "Facilitator Admin Dashboard"])

if mode == "Client Assessment Portal":
    url_code = st.query_params.get("couple", "")
    st.subheader("Step 1: Your Details")
    c1, c2 = st.columns(2)
    full_name = c1.text_input("Your Full Name *")
    age = c2.number_input("Your Age", min_value=18, max_value=100, value=30)
    partner_name = c1.text_input("Partner's Full Name")
    couple_code = c2.text_input("Couple Reference Code", value=url_code)

    choice = st.selectbox("Step 2: Select Assessment", ["The Love & Personality Profile (18 Questions)", "Couple Communication Quality & Style (12 Questions)"])

    if choice == "The Love & Personality Profile (18 Questions)":
        st.caption("Rate from 1 (Strongly Disagree) to 5 (Strongly Agree) based on the past 6-12 months.")
        with st.form("lp_form"):
            ans = {i: st.slider(q, 1, 5, 3) for i, q in enumerate(QUESTIONS_LP, 1)}
            if st.form_submit_button("Submit Love & Personality Profile"):
                if not full_name.strip():
                    st.error("Please enter your full name.")
                else:
                    scores = calculate_love_personality(ans)
                    existing = supabase.table("clients").select("*").eq("full_name", full_name.strip()).execute()
                    cid = existing.data[0]["id"] if existing.data else supabase.table("clients").insert({"full_name": full_name.strip(), "age": age, "partner_name": partner_name.strip(), "couple_code": couple_code.strip().upper()}).execute().data[0]["id"]
                    supabase.table("love_personality_assessments").insert({"client_id": cid, "raw_answers": ans, "words_of_affirmation": scores["Words of affirmation"], "quality_time": scores["Quality time"], "acts_of_service": scores["Acts of service"], "receiving_gifts": scores["Receiving gifts"], "physical_touch": scores["Physical touch"], "explorer": scores["Explorer"], "builder": scores["Builder"], "director": scores["Director"], "negotiator": scores["Negotiator"]}).execute()
                    st.success("Thank you! Your Love & Personality Profile has been submitted.")
    else:
        st.caption("Rate from 1 (Never) to 5 (Almost always) over the past 3 months.")
        with st.form("comm_form"):
            ans = {i: st.slider(q, 1, 5, 3) for i, q in enumerate(QUESTIONS_COMM, 1)}
            if st.form_submit_button("Submit Communication Questionnaire"):
                if not full_name.strip():
                    st.error("Please enter your full name.")
                else:
                    scores = calculate_communication(ans)
                    existing = supabase.table("clients").select("*").eq("full_name", full_name.strip()).execute()
                    cid = existing.data[0]["id"] if existing.data else supabase.table("clients").insert({"full_name": full_name.strip(), "age": age, "partner_name": partner_name.strip(), "couple_code": couple_code.strip().upper()}).execute().data[0]["id"]
                    supabase.table("communication_assessments").insert({"client_id": cid, "raw_answers": ans, "overall_score": scores["overall"], "constructive_score": scores["constructive"], "negative_score": scores["negative"], "avoidant_score": scores["avoidant"], "pressuring_score": scores["pressuring"]}).execute()
                    st.success("Thank you! Your Communication Questionnaire has been submitted.")
else:
    pwd = st.sidebar.text_input("Facilitator Password", type="password")
    if pwd != st.secrets.get("ADMIN_PASSWORD", "betterlife2026"):
        st.warning("Enter Facilitator Password in the left sidebar.")
        st.stop()
    clients = supabase.table("clients").select("*").order("created_at", desc=True).execute().data
    if not clients:
        st.info("No submissions yet.")
        st.stop()
    tab1, tab2 = st.tabs(["Couple Side-by-Side Comparison", "Individual Reports & PDF Export"])
    with tab1:
        codes = sorted(list(set(c["couple_code"] for c in clients if c.get("couple_code"))))
        if not codes:
            st.info("No couple codes found yet.")
        else:
            sel_code = st.selectbox("Select Couple Code", codes)
            members = [c for c in clients if c.get("couple_code") == sel_code]
            cols = st.columns(len(members))
            for idx, m in enumerate(members):
                with cols[idx]:
                    st.markdown(f"<div class='partner-banner'>{m['full_name']} (Age {m.get('age', 'N/A')})</div>", unsafe_allow_html=True)
                    lp = supabase.table("love_personality_assessments").select("*").eq("client_id", m["id"]).order("created_at", desc=True).execute().data
                    cm = supabase.table("communication_assessments").select("*").eq("client_id", m["id"]).order("created_at", desc=True).execute().data
                    if lp:
                        d = lp[0]
                        st.write(f"Physical Touch: **{d['physical_touch']}/10** | Words: **{d['words_of_affirmation']}/10** | Acts: **{d['acts_of_service']}/10** | Time: **{d['quality_time']}/10** | Gifts: **{d['receiving_gifts']}/10**")
                        st.write(f"Negotiator: **{d['negotiator']}/10** | Explorer: **{d['explorer']}/10** | Builder: **{d['builder']}/10** | Director: **{d['director']}/10**")
                        st.download_button("Download Love PDF", generate_love_pdf(m, d), f"{m['full_name']}_Love.pdf", "application/pdf", key=f"lp_{m['id']}")
                    if cm:
                        cd = cm[0]
                        st.write(f"Communication: **{cd['overall_score']}/60** (Constructive: {cd['constructive_score']}, Negative: {cd['negative_score']}, Avoidant: {cd['avoidant_score']}, Pressuring: {cd['pressuring_score']})")
                        st.download_button("Download Comm PDF", generate_comm_pdf(m, cd), f"{m['full_name']}_Comm.pdf", "application/pdf", key=f"cm_{m['id']}")
    with tab2:
        cmap = {f"{c['full_name']} ({c.get('couple_code') or 'Individual'})": c for c in clients}
        sc = cmap[st.selectbox("Select Individual Client", list(cmap.keys()))]
        lp = supabase.table("love_personality_assessments").select("*").eq("client_id", sc["id"]).order("created_at", desc=True).execute().data
        cm = supabase.table("communication_assessments").select("*").eq("client_id", sc["id"]).order("created_at", desc=True).execute().data
        if lp:
            st.download_button("Download Love & Personality PDF", generate_love_pdf(sc, lp[0]), f"{sc['full_name']}_Love_Report.pdf", "application/pdf")
        if cm:
            st.download_button("Download Communication PDF", generate_comm_pdf(sc, cm[0]), f"{sc['full_name']}_Comm_Report.pdf", "application/pdf")
