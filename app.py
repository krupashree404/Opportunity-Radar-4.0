import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
from datetime import date

# =========================================================
# OPPORTUNITY RADAR 4.0 — PREMIUM UI
# Existing radar.db and opportunities.csv are preserved.
# =========================================================

st.set_page_config(
    page_title="Opportunity Radar 4.0",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "opportunities.csv"
DB_FILE = BASE_DIR / "radar.db"

# ------------------------- DESIGN -------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #0b1120;
    --panel: #151f36;
    --panel2: #1c2945;
    --line: #2d3c5e;
    --muted: #a9b8d4;
    --purple: #8b78f5;
    --blue: #5795f5;
}
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background:
      radial-gradient(circle at 78% 8%, rgba(91, 92, 220, .18), transparent 30%),
      linear-gradient(135deg, #0b1120 0%, #111a31 55%, #101a34 100%);
    color: #f8fafc;
}
.block-container {
    max-width: 1500px;
    padding-top: 1.35rem;
    padding-bottom: 3rem;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #131e36, #10192e);
    border-right: 1px solid #2b3958;
}
[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.3rem;
}
h1, h2, h3, h4, p, label, .stMarkdown {
    color: #f4f7ff;
}
h1 { font-weight: 800 !important; letter-spacing: -.8px; }
h2, h3 { font-weight: 700 !important; }
small, [data-testid="stCaptionContainer"] {
    color: #a9b8d4 !important;
}
div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #202e4d, #192641);
    border: 1px solid #35476c;
    padding: 17px 19px;
    border-radius: 17px;
    box-shadow: 0 8px 22px rgba(0,0,0,.12);
}
div[data-testid="stMetric"] label {
    color: #b8c7e2 !important;
    font-size: .83rem;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #fff !important;
    font-weight: 800;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(26, 39, 66, .72);
    border: 1px solid #344666;
    border-radius: 17px;
}
.stButton > button, .stLinkButton > a, button[kind="primary"] {
    background: linear-gradient(100deg, #765ee8, #477fdf);
    color: white !important;
    border: 0;
    border-radius: 11px;
    font-weight: 700;
    min-height: 2.55rem;
    transition: .2s ease;
}
.stButton > button:hover, .stLinkButton > a:hover {
    border: 1px solid #b5aaff;
    filter: brightness(1.1);
    transform: translateY(-1px);
}
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"],
.stMultiSelect div[data-baseweb="select"], .stDateInput input {
    background: #202d49 !important;
    color: #f8fafc !important;
    border-color: #3a4d70 !important;
    border-radius: 10px !important;
}
.stRadio > div {
    gap: 9px;
}
div[role="radiogroup"] {
    display: flex;
    flex-wrap: wrap;
    gap: 9px;
    align-items: center;
    padding: 7px 2px 12px 2px;
    overflow: visible;
}
div[role="radiogroup"] label {
    background: #1a2947;
    border: 1px solid #344768;
    border-radius: 12px;
    padding: 8px 13px;
    transition: .2s;
}
div[role="radiogroup"] label:hover {
    background: #293b60;
    border-color: #8172e8;
}
div[role="radiogroup"] label p {
    font-weight: 600;
    font-size: .88rem;
}
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #8b78f5, #5795f5);
}
hr {
    border-color: #30405f;
    margin: 1.15rem 0;
}
[data-testid="stExpander"] {
    border: 1px solid #354766;
    border-radius: 13px;
    background: rgba(25, 39, 66, .55);
}
[data-testid="stDataFrame"] {
    border: 1px solid #354766;
    border-radius: 12px;
}
div[data-testid="stAlert"] {
    border-radius: 12px;
}
.or-hero {
    background: linear-gradient(115deg, rgba(105, 82, 218, .27), rgba(53, 126, 219, .17));
    border: 1px solid #465887;
    border-radius: 22px;
    padding: 25px 28px;
    margin: 8px 0 20px 0;
}
.or-eyebrow {
    color: #b9b5ff;
    text-transform: uppercase;
    letter-spacing: 1.7px;
    font-size: .72rem;
    font-weight: 800;
}
.or-subtitle {
    color: #c0cce2;
    font-size: .98rem;
}
.or-pill {
    display: inline-block;
    padding: 5px 10px;
    border-radius: 99px;
    background: rgba(139,120,245,.18);
    border: 1px solid rgba(169,154,255,.4);
    color: #ded8ff;
    font-size: .78rem;
    font-weight: 700;
}
.or-section {
    color: #f4f7ff;
    font-weight: 800;
    font-size: 1.25rem;
    margin: 12px 0;
}
@media (max-width: 850px) {
    .block-container { padding-left: 1rem; padding-right: 1rem; }
    div[role="radiogroup"] { flex-wrap: nowrap; overflow-x: auto; }
}
</style>
""", unsafe_allow_html=True)

# ------------------------- DATABASE -------------------------
def db():
    return sqlite3.connect(DB_FILE)

def init_db():
    # CREATE TABLE IF NOT EXISTS never deletes existing records.
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS applications(
                title TEXT,
                organization TEXT,
                status TEXT DEFAULT 'Interested',
                saved INTEGER DEFAULT 0,
                notes TEXT DEFAULT '',
                PRIMARY KEY(title, organization)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS certificates(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                provider TEXT,
                date_completed TEXT,
                credential_link TEXT
            )
        """)

init_db()

def get_records():
    with db() as conn:
        return pd.read_sql_query("SELECT * FROM applications", conn)

def get_record(title, organization):
    with db() as conn:
        return conn.execute("""
            SELECT status, saved, notes FROM applications
            WHERE title=? AND organization=?
        """, (title, organization)).fetchone()

def update_application(title, organization, status=None, saved=None, notes=None):
    with db() as conn:
        conn.execute("""
            INSERT OR IGNORE INTO applications(title, organization)
            VALUES (?, ?)
        """, (title, organization))
        if status is not None:
            conn.execute("""
                UPDATE applications SET status=?
                WHERE title=? AND organization=?
            """, (status, title, organization))
        if saved is not None:
            conn.execute("""
                UPDATE applications SET saved=?
                WHERE title=? AND organization=?
            """, (saved, title, organization))
        if notes is not None:
            conn.execute("""
                UPDATE applications SET notes=?
                WHERE title=? AND organization=?
            """, (notes, title, organization))

def add_certificate(name, provider, completed, link):
    with db() as conn:
        conn.execute("""
            INSERT INTO certificates(name, provider, date_completed, credential_link)
            VALUES (?, ?, ?, ?)
        """, (name, provider, completed, link))

def get_certificates():
    with db() as conn:
        return pd.read_sql_query(
            "SELECT * FROM certificates ORDER BY id DESC", conn
        )

def delete_certificate(cert_id):
    with db() as conn:
        conn.execute("DELETE FROM certificates WHERE id=?", (int(cert_id),))

# ------------------------- OPPORTUNITY DATA -------------------------
@st.cache_data
def load_data():
    if not DATA_FILE.exists():
        return pd.DataFrame()
    data = pd.read_csv(DATA_FILE)
    data.columns = data.columns.str.strip().str.lower()
    data = data.fillna("")
    defaults = {
        "title": "", "category": "Other", "organization": "Unknown",
        "skills": "", "interests": "", "branch": "All", "year": "All",
        "deadline": "", "link": "", "description": "",
        "cost_type": "Not specified", "mode": "Not specified",
        "min_year": "1", "max_year": "4"
    }
    for col, default in defaults.items():
        if col not in data.columns:
            data[col] = default
    return data

df = load_data()

def words(value):
    return {
        x.strip().lower()
        for x in str(value).replace(",", " ").replace("/", " ").split()
        if x.strip()
    }

def year_number(value, default):
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return default

def calculate_match(row, skills, interests, branch_value, year_value):
    required = words(row["skills"])
    wanted = words(row["interests"])
    skill_score = len(required & skills) / len(required) * 40 if required else 0
    interest_score = len(wanted & interests) / len(wanted) * 25 if wanted else 0
    branches = words(row["branch"])
    branch_score = 15 if not branches or "all" in branches or branch_value.lower() in branches else 0
    min_year = year_number(row["min_year"], 1)
    max_year = year_number(row["max_year"], 4)
    year_score = 10 if min_year <= year_value <= max_year else 0
    try:
        deadline = pd.to_datetime(row["deadline"]).date()
        deadline_score = 10 if deadline >= date.today() else 0
    except (ValueError, TypeError):
        deadline_score = 5
    return round(skill_score + interest_score + branch_score + year_score + deadline_score)

def check_eligibility(row, branch_value, year_value, skills):
    reasons = []
    branches = words(row["branch"])
    min_year = year_number(row["min_year"], 1)
    max_year = year_number(row["max_year"], 4)
    if branches and "all" not in branches and branch_value.lower() not in branches:
        reasons.append("Your branch is not listed as eligible.")
    if year_value < min_year or year_value > max_year:
        reasons.append(f"Eligible college years: {min_year} to {max_year}.")
    try:
        if pd.to_datetime(row["deadline"]).date() < date.today():
            reasons.append("The listed deadline has passed.")
    except (ValueError, TypeError):
        pass
    missing = words(row["skills"]) - skills
    if reasons:
        return "Not eligible based on listed rules", reasons, missing
    if missing:
        return "Potentially eligible — skill gaps found", [], missing
    return "Meets listed criteria", [], missing

# ------------------------- STUDENT PROFILE -------------------------
st.sidebar.markdown("## 👤 Student Profile")
st.sidebar.caption("Personalize your opportunity matches")

student_name = st.sidebar.text_input("Student name", "Student")
branch = st.sidebar.selectbox(
    "College branch",
    ["CSE", "ISE", "ECE", "EEE", "Mechanical", "Civil", "AI & ML", "Other"]
)
year = st.sidebar.selectbox("Year of study", [1, 2, 3, 4], index=1)

skill_options = [
    "Python", "Java", "C", "C++", "SQL", "HTML", "CSS", "JavaScript",
    "Git", "AI", "ML", "Pandas", "Communication", "Leadership",
    "Data Analysis", "UI/UX"
]
skills_selected = st.sidebar.multiselect(
    "Your skills", skill_options, default=["Python", "C"]
)
interest_options = [
    "AI", "ML", "Development", "Web Development", "Data",
    "Innovation", "Education", "Cybersecurity", "Research", "Design"
]
interests_selected = st.sidebar.multiselect(
    "Your interests", interest_options, default=["AI", "Development"]
)
student_skills = {x.lower() for x in skills_selected}
student_interests = {x.lower() for x in interests_selected}

st.sidebar.divider()
st.sidebar.markdown("### 📄 Resume Scanner")
resume = st.sidebar.file_uploader("Upload text resume", type=["txt"])
if resume:
    resume_text = resume.getvalue().decode("utf-8", errors="ignore").lower()
    detected = [s for s in skill_options if s.lower() in resume_text]
    student_skills.update(s.lower() for s in detected)
    st.sidebar.success(
        "Detected: " + (", ".join(detected) if detected else "No listed skills")
    )

profile_items = [bool(student_name.strip()), bool(branch), bool(year),
                 bool(skills_selected), bool(interests_selected)]
profile_score = round(sum(profile_items) / len(profile_items) * 100)
st.sidebar.divider()
st.sidebar.caption("PROFILE COMPLETION")
st.sidebar.progress(profile_score / 100)
st.sidebar.caption(f"{profile_score}% complete")

# ------------------------- MATCH CALCULATION -------------------------
if not df.empty:
    result = df.copy()
    result["score"] = result.apply(
        lambda row: calculate_match(
            row, student_skills, student_interests, branch, year
        ), axis=1
    )
    result = result.sort_values("score", ascending=False).reset_index(drop=True)
else:
    result = pd.DataFrame()

# ------------------------- NAVIGATION -------------------------
nav_groups = {
    "🏠 Dashboard": ["Dashboard"],
    "💼 Opportunities": [
        "Explore Opportunities", "Saved Opportunities", "Compare Opportunities"
    ],
    "🎯 Career Tools": [
        "Eligibility Checker", "Career Path Predictor", "Application Readiness",
        "Hackathon Matchmaker", "Skill Gap Analyzer", "Deadline Tracker"
    ],
    "📋 Applications": ["My Applications"],
    "🏆 Achievements": ["Certificate Portfolio"],
    "🤖 AI Assistant": ["Interview Assistant"]
}

st.markdown("""
<div class="or-hero">
  <div class="or-eyebrow">Student opportunity & career platform</div>
  <h1 style="margin:5px 0 4px 0;">🚀 Opportunity Radar 4.0</h1>
  <div class="or-subtitle">Discover opportunities. Build skills. Prepare for your career.</div>
</div>
""", unsafe_allow_html=True)

nav_category = st.radio(
    "Main Navigation", list(nav_groups.keys()),
    horizontal=True, label_visibility="collapsed", key="main_navigation"
)
sub_pages = nav_groups[nav_category]
if len(sub_pages) == 1:
    page = sub_pages[0]
else:
    page = st.radio(
        "Select Feature", sub_pages, horizontal=True,
        key=f"sub_{nav_category}", label_visibility="collapsed"
    )
st.divider()

# ------------------------- SHARED CARD -------------------------
def show_card(row, key_prefix):
    title = str(row["title"])
    org = str(row["organization"])
    record = get_record(title, org)
    status = record[0] if record else "Interested"
    saved = bool(record[1]) if record else False
    notes = record[2] if record else ""
    # A stable key based on the listing prevents collisions across pages.
    safe_key = f"{key_prefix}_{abs(hash((title, org))) % 10000000}"

    with st.container(border=True):
        left, right = st.columns([4, 1])
        with left:
            st.subheader(title)
            st.caption(f"{row['category']}  ·  {org}")
        with right:
            st.markdown(
                f'<div style="text-align:right"><span class="or-pill">{int(row["score"])}% MATCH</span></div>',
                unsafe_allow_html=True
            )
        st.progress(max(0, min(100, int(row["score"]))) / 100)
        if str(row["description"]).strip():
            st.write(row["description"])
        info1, info2, info3 = st.columns(3)
        info1.caption(f"🧩 Skills: {row['skills'] or 'Not specified'}")
        info2.caption(f"💰 {row['cost_type']} · {row['mode']}")
        info3.caption(f"📅 {row['deadline'] or 'No deadline listed'}")
        st.caption(f"Application status: **{status}**")
        a, b = st.columns([1, 2])
        with a:
            label = "🔖 Saved" if saved else "＋ Save opportunity"
            if st.button(label, key=f"{safe_key}_save", use_container_width=True):
                update_application(title, org, saved=0 if saved else 1)
                st.rerun()
        with b:
            statuses = ["Interested", "Applying", "Submitted", "Selected", "Completed"]
            new_status = st.selectbox(
                "Application status", statuses,
                index=statuses.index(status) if status in statuses else 0,
                key=f"{safe_key}_status"
            )
            if st.button("Update status", key=f"{safe_key}_update"):
                update_application(title, org, status=new_status)
                st.rerun()
        with st.expander("📝 Application notes"):
            new_note = st.text_area("Your notes", value=notes, key=f"{safe_key}_notes")
            if st.button("Save note", key=f"{safe_key}_note_save"):
                update_application(title, org, notes=new_note)
                st.success("Note saved.")
        link = str(row["link"])
        if link.startswith(("https://", "http://")):
            st.link_button("Open official listing ↗", link)

# ------------------------- DASHBOARD -------------------------
if page == "Dashboard":
    st.markdown(f"## Welcome back, {student_name}! 👋")
    st.caption("Here is your career progress at a glance.")
    records = get_records()
    total_saved = int(records["saved"].sum()) if not records.empty else 0
    submitted_count = int((records["status"] == "Submitted").sum()) if not records.empty else 0
    completed_count = int((records["status"] == "Completed").sum()) if not records.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Opportunities", len(result), help="Listings currently loaded from opportunities.csv")
    c2.metric("Saved", total_saved)
    c3.metric("Applications submitted", submitted_count)
    c4.metric("Completed", completed_count)

    st.markdown('<div class="or-section">🔥 Best matches for you</div>', unsafe_allow_html=True)
    if result.empty:
        st.info("No opportunity listings found. Add rows to opportunities.csv to get started.")
    else:
        for _, row in result.head(3).iterrows():
            show_card(row, "dashboard")

    if not df.empty:
        st.markdown('<div class="or-section">📊 Opportunity categories</div>', unsafe_allow_html=True)
        st.bar_chart(df["category"].value_counts())

    st.markdown('<div class="or-section">🏆 Your achievements</div>', unsafe_allow_html=True)
    ach1, ach2, ach3 = st.columns(3)
    ach1.metric("Explorer", "Unlocked")
    ach2.metric("Collector", "Unlocked" if total_saved >= 1 else "In progress")
    ach3.metric("Applicant", "Unlocked" if submitted_count >= 1 else "In progress")
    if total_saved >= 5:
        st.success("⭐ Opportunity Hunter — You have saved five or more opportunities!")
    if completed_count >= 1:
        st.success("🏆 Achiever — You have completed an opportunity!")

# ------------------------- EXPLORE -------------------------
elif page == "Explore Opportunities":
    st.header("🔎 Explore Opportunities")
    if result.empty:
        st.info("No opportunity listings found. Check your opportunities.csv file.")
    else:
        search = st.text_input("Search by title, skill, organization or keyword")
        categories = ["All"] + sorted(result["category"].astype(str).unique().tolist())
        f1, f2, f3 = st.columns(3)
        category = f1.selectbox("Category", categories)
        cost = f2.selectbox("Cost", ["All", "Free", "Paid"])
        mode = f3.selectbox("Mode", ["All", "Online", "Offline"])
        minimum_score = st.slider("Minimum match score", 0, 100, 0)
        filtered = result.copy()
        if category != "All":
            filtered = filtered[filtered["category"] == category]
        if cost != "All":
            filtered = filtered[filtered["cost_type"].astype(str).str.lower() == cost.lower()]
        if mode != "All":
            filtered = filtered[filtered["mode"].astype(str).str.lower() == mode.lower()]
        if search:
            mask = filtered.apply(
                lambda r: search.lower() in (
                    str(r["title"]) + " " + str(r["skills"]) + " " +
                    str(r["organization"]) + " " + str(r["description"])
                ).lower(), axis=1
            )
            filtered = filtered[mask]
        filtered = filtered[filtered["score"] >= minimum_score]
        st.caption(f"Showing {len(filtered)} matching opportunities")
        for _, row in filtered.iterrows():
            show_card(row, "explore")

# ------------------------- SAVED -------------------------
elif page == "Saved Opportunities":
    st.header("🔖 Saved Opportunities")
    records = get_records()
    if records.empty or not records["saved"].any():
        st.info("You have not saved any opportunities yet.")
    else:
        saved = records[records["saved"] == 1]
        for _, item in saved.iterrows():
            matches = result[
                (result["title"] == item["title"]) &
                (result["organization"] == item["organization"])
            ]
            if not matches.empty:
                show_card(matches.iloc[0], "saved")
            else:
                st.warning(
                    f"{item['title']} — {item['organization']} is saved in your database, "
                    "but is not present in the current opportunities.csv."
                )

# ------------------------- COMPARE -------------------------
elif page == "Compare Opportunities":
    st.header("⚖️ Compare Opportunities")
    if len(result) < 2:
        st.info("At least two opportunities are needed for comparison.")
    else:
        titles = result["title"].tolist()
        a_col, b_col = st.columns(2)
        first = a_col.selectbox("First opportunity", titles, key="first_compare")
        second = b_col.selectbox(
            "Second opportunity", titles,
            index=1 if len(titles) > 1 else 0, key="second_compare"
        )
        if first == second:
            st.warning("Choose two different opportunities to compare.")
        else:
            a = result[result["title"] == first].iloc[0]
            b = result[result["title"] == second].iloc[0]
            comparison = pd.DataFrame({
                "Feature": ["Category", "Organization", "Match score", "Skills",
                            "Deadline", "Cost", "Mode"],
                "First opportunity": [a["category"], a["organization"],
                    f"{a['score']}%", a["skills"], a["deadline"], a["cost_type"], a["mode"]],
                "Second opportunity": [b["category"], b["organization"],
                    f"{b['score']}%", b["skills"], b["deadline"], b["cost_type"], b["mode"]]
            })
            st.dataframe(comparison, use_container_width=True, hide_index=True)

# ------------------------- ELIGIBILITY -------------------------
elif page == "Eligibility Checker":
    st.header("✅ Opportunity Eligibility Checker")
    if result.empty:
        st.info("Add opportunities to opportunities.csv to use this feature.")
    else:
        selected = st.selectbox("Choose an opportunity", result["title"].tolist())
        row = result[result["title"] == selected].iloc[0]
        outcome, reasons, missing = check_eligibility(row, branch, year, student_skills)
        st.subheader(selected)
        if outcome == "Meets listed criteria":
            st.success("✅ " + outcome)
        elif outcome.startswith("Potentially"):
            st.warning("⚠️ " + outcome)
        else:
            st.error("❌ " + outcome)
        if reasons:
            st.write("Eligibility issues:")
            for reason in reasons:
                st.write(f"- {reason}")
        if missing:
            st.write("Skills to improve:")
            for skill in sorted(missing):
                st.write(f"- {skill.title()}")
        st.info("This is an estimate based on listing data. Confirm eligibility with the official organizer.")

# ------------------------- CAREER PATH -------------------------
elif page == "Career Path Predictor":
    st.header("🧭 Career Path Predictor")
    career_paths = {
        "AI Engineer": {
            "skills": ["Python", "Mathematics", "Machine Learning", "Deep Learning", "SQL"],
            "projects": ["AI chatbot", "Image classifier", "Recommendation system"],
            "opportunities": ["AI internships", "ML hackathons", "AI courses"]
        },
        "Web Developer": {
            "skills": ["HTML", "CSS", "JavaScript", "React", "Git"],
            "projects": ["Portfolio website", "E-commerce website", "Task management app"],
            "opportunities": ["Web development internships", "Web competitions", "Frontend courses"]
        },
        "Data Analyst": {
            "skills": ["Python", "SQL", "Excel", "Pandas", "Data Visualization"],
            "projects": ["Sales dashboard", "Student data analysis", "Survey analysis"],
            "opportunities": ["Data internships", "Analytics courses", "Data competitions"]
        },
        "Cybersecurity Analyst": {
            "skills": ["Networking", "Linux", "Python", "Security fundamentals"],
            "projects": ["Security awareness dashboard", "Log analysis project", "Network concepts report"],
            "opportunities": ["Cybersecurity courses", "Security competitions", "Cybersecurity internships"]
        }
    }
    goal = st.selectbox("Choose your career goal", list(career_paths.keys()))
    path = career_paths[goal]
    st.markdown(f'<div class="or-pill">YOUR ROADMAP · {goal.upper()}</div>', unsafe_allow_html=True)
    st.subheader("Suggested learning roadmap")
    for i, skill in enumerate(path["skills"], 1):
        st.write(f"{i}. {skill}")
    st.subheader("💡 Suggested projects")
    for project in path["projects"]:
        st.write(f"- {project}")
    st.subheader("🎯 Recommended opportunity types")
    for opportunity in path["opportunities"]:
        st.write(f"- {opportunity}")
    st.info("This is a rule-based career roadmap suggestion, not a prediction of employment.")

# ------------------------- APPLICATION READINESS -------------------------
elif page == "Application Readiness":
    st.header("📋 Application Readiness Checker")
    if result.empty:
        st.info("Add opportunities first.")
    else:
        selected = st.selectbox("Select an opportunity", result["title"].tolist())
        st.caption(f"Preparing for: {selected}")
        st.write("Complete this checklist before applying.")
        checklist = [
            st.checkbox("Resume is ready", key="ready_resume"),
            st.checkbox("Relevant project / GitHub link is ready", key="ready_project"),
            st.checkbox("Certificates are organized", key="ready_cert"),
            st.checkbox("Required skills have been reviewed", key="ready_skills"),
            st.checkbox("Official eligibility has been checked", key="ready_eligibility"),
            st.checkbox("Application form details are ready", key="ready_form")
        ]
        score = round(sum(checklist) / len(checklist) * 100)
        st.subheader("Your readiness score")
        st.progress(score / 100)
        st.metric("Readiness", f"{score}%")
        if score == 100:
            st.success("All preparation checklist items completed!")
        else:
            st.warning(f"{len(checklist) - sum(checklist)} preparation items remaining.")
        st.caption("This score measures checklist completion only; it does not estimate selection chances.")

# ------------------------- HACKATHON MATCHMAKER -------------------------
elif page == "Hackathon Matchmaker":
    st.header("🚀 Hackathon Matchmaker")
    if result.empty:
        st.info("Add hackathon listings to use this feature.")
    else:
        hackathons = result[result["category"].astype(str).str.lower() == "hackathon"].copy()
        if hackathons.empty:
            st.info("No hackathon listings are available in your CSV.")
        else:
            c1, c2 = st.columns(2)
            participation = c1.selectbox("Preferred mode", ["All", "Online", "Offline"])
            cost_preference = c2.selectbox("Registration preference", ["All", "Free", "Paid"])
            skill_search = st.text_input("Preferred technology (e.g. Python, AI, Web)")
            if participation != "All":
                hackathons = hackathons[hackathons["mode"].astype(str).str.lower() == participation.lower()]
            if cost_preference != "All":
                hackathons = hackathons[hackathons["cost_type"].astype(str).str.lower() == cost_preference.lower()]
            if skill_search:
                hackathons = hackathons[hackathons["skills"].astype(str).str.contains(skill_search, case=False, na=False)]
            st.caption(f"Found {len(hackathons)} matching hackathons")
            for _, row in hackathons.iterrows():
                show_card(row, "hackathon")

# ------------------------- SKILL GAP -------------------------
elif page == "Skill Gap Analyzer":
    st.header("🧠 Skill Gap Analyzer")
    if result.empty:
        st.info("Add opportunities first.")
    else:
        selected = st.selectbox("Choose an opportunity", result["title"].tolist())
        row = result[result["title"] == selected].iloc[0]
        required = words(row["skills"])
        matched = required & student_skills
        missing = required - student_skills
        c1, c2, c3 = st.columns(3)
        c1.metric("Required skills", len(required))
        c2.metric("Skills you have", len(matched))
        c3.metric("Skills to learn", len(missing))
        st.subheader("✅ Matching skills")
        st.write(", ".join(sorted(x.title() for x in matched)) or "None yet")
        st.subheader("📚 Skills to improve")
        st.write(", ".join(sorted(x.title() for x in missing)) or "No missing listed skills")
        if required:
            st.progress(len(matched) / len(required))

# ------------------------- DEADLINE TRACKER -------------------------
elif page == "Deadline Tracker":
    st.header("⏳ Deadline Tracker")
    upcoming = []
    for _, row in result.iterrows():
        try:
            deadline = pd.to_datetime(row["deadline"]).date()
            days_left = (deadline - date.today()).days
            if days_left >= 0:
                item = row.copy()
                item["days_left"] = days_left
                upcoming.append(item)
        except (ValueError, TypeError):
            pass
    if upcoming:
        deadlines = pd.DataFrame(upcoming).sort_values("days_left")
        for _, row in deadlines.iterrows():
            days = int(row["days_left"])
            with st.container(border=True):
                c1, c2 = st.columns([4, 1])
                c1.subheader(row["title"])
                c1.caption(f"{row['organization']} · Deadline: {row['deadline']}")
                c2.metric("Days left", days)
                if days <= 3:
                    st.warning("Closing soon — check the official listing.")
                elif days <= 7:
                    st.info("Upcoming deadline")
                else:
                    st.success("Time available")
    else:
        st.info("No upcoming deadlines found.")

# ------------------------- APPLICATIONS -------------------------
elif page == "My Applications":
    st.header("📌 My Applications")
    records = get_records()
    if records.empty:
        st.info("No applications tracked yet. Save an opportunity or update its status to begin.")
    else:
        st.dataframe(records[["title", "organization", "status", "notes"]],
                     use_container_width=True, hide_index=True)
        st.subheader("Application status overview")
        st.bar_chart(records["status"].value_counts())

# ------------------------- CERTIFICATE PORTFOLIO -------------------------
elif page == "Certificate Portfolio":
    st.header("🏅 My Certificate Portfolio")
    st.caption("Keep your learning achievements organized in one place.")
    with st.container(border=True):
        st.subheader("＋ Add a certificate")
        with st.form("certificate_form", clear_on_submit=True):
            cert_name = st.text_input("Certificate name")
            provider = st.text_input("Issuing organization")
            completed = st.date_input("Date completed", value=date.today(), max_value=date.today())
            credential_link = st.text_input("Certificate verification link (optional)")
            submitted = st.form_submit_button("Add certificate")
            if submitted:
                if cert_name.strip() and provider.strip():
                    add_certificate(cert_name.strip(), provider.strip(),
                                    str(completed), credential_link.strip())
                    st.success("Certificate added!")
                    st.rerun()
                else:
                    st.error("Enter the certificate name and issuing organization.")
    certificates = get_certificates()
    st.subheader("Your certificates")
    if certificates.empty:
        st.info("No certificates added yet.")
    else:
        st.metric("Total certificates", len(certificates))
        cols = st.columns(2)
        for idx, (_, cert) in enumerate(certificates.iterrows()):
            with cols[idx % 2]:
                with st.container(border=True):
                    st.markdown("### 🏅 " + str(cert["name"]))
                    st.caption(str(cert["provider"]))
                    st.write("Completed:", cert["date_completed"])
                    link = str(cert["credential_link"])
                    if link.startswith(("https://", "http://")):
                        st.link_button("View certificate ↗", link, use_container_width=True)
                    if st.button("Delete certificate", key=f"delete_cert_{cert['id']}"):
                        delete_certificate(cert["id"])
                        st.rerun()

# ------------------------- INTERVIEW ASSISTANT -------------------------
elif page == "Interview Assistant":
    st.header("🤖 Interview Preparation Assistant")
    st.caption("Practice common questions and prepare structured answers.")
    interview_questions = {
        "Python": [
            "What is Python?",
            "What is the difference between a list and a tuple?",
            "What are Python functions?",
            "What is object-oriented programming?",
            "What is exception handling?"
        ],
        "Java": [
            "What is Java?", "What is JVM?", "What is inheritance?",
            "What is method overloading?", "What is an interface?"
        ],
        "SQL": [
            "What is a database?", "What is a primary key?",
            "What is a foreign key?", "What is the difference between DELETE and DROP?",
            "What is a JOIN?"
        ],
        "Web Development": [
            "What is HTML?", "What is CSS?", "What is JavaScript?",
            "What is responsive design?",
            "What is the difference between frontend and backend?"
        ],
        "HR Interview": [
            "Tell me about yourself.", "What are your strengths?",
            "Why are you interested in this opportunity?",
            "How do you work in a team?", "What are your learning goals?"
        ]
    }
    topic = st.selectbox("Select interview topic", list(interview_questions.keys()))
    st.subheader(f"{topic} practice questions")
    for i, question in enumerate(interview_questions[topic], 1):
        with st.expander(f"Question {i}: {question}"):
            answer = st.text_area("Write your practice answer", key=f"interview_{topic}_{i}")
            if st.button("Show answer guidance", key=f"guidance_{topic}_{i}"):
                st.info(
                    "A strong answer usually includes: (1) a clear definition, "
                    "(2) a short explanation, and (3) one practical example. "
                    "Use your own words and keep the answer focused."
                )
                if answer.strip():
                    st.success("Good start. Review your answer for clarity and add a practical example.")

# ------------------------- FOOTER -------------------------
st.divider()
st.markdown("""
<div style="text-align:center; padding:8px 0 2px 0;">
  <div style="font-weight:800; color:#cbd7f0;">🚀 Opportunity Radar 4.0</div>
  <div style="font-size:.78rem; color:#91a3c5;">
    Student Opportunity & Career Platform · Prototype
  </div>
  <div style="font-size:.72rem; color:#7185aa; margin-top:5px;">
    Verify eligibility, deadlines, fees and application details on official organizer websites.
  </div>
</div>
""", unsafe_allow_html=True)
