import streamlit as st, pickle, pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="EduPredict", page_icon="📘", layout="wide")
FEATURES = ["G1", "G2", "absences", "studytime", "failures"]
NAMES = {"G1": "Test 1 marks", "G2": "Test 2 marks", "absences": "Days absent",
         "studytime": "Study habit", "failures": "Previous failures",
         "trend": "Marks trend (Test 1 to Test 2)"}
STUDY = ["Low", "Medium", "High", "Very high"]
PASS_OPTIONS = [33, 35, 40, 50]

NAVY, INK, MUTED, LINE, BG, WHITE = "#1B2A41", "#1F2937", "#6B7280", "#D9DEE5", "#F5F6F8", "#FFFFFF"
RED, AMBER, GREEN = "#B42318", "#B54708", "#027A48"

CSS = """
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap');
html, body, [class*="css"] {font-family: 'IBM Plex Sans','Segoe UI',Arial,sans-serif;}
#MainMenu, footer {visibility: hidden;}
:root, .stApp {color-scheme: light;}
.stApp {background: @BG;}
.stApp, .stApp p, .stApp label, .stApp li, .stApp small {color: @INK;}
section[data-testid="stSidebar"] {background: @WHITE; border-right: 1px solid @LINE;}
section[data-testid="stSidebar"] * {color: @INK;}
header[data-testid="stHeader"] {background: @BG !important;}
.block-container {padding-top: 1.2rem; max-width: 1200px;}

[data-baseweb="input"], [data-baseweb="base-input"], [data-testid="stNumberInputContainer"] {
    background-color: @WHITE !important; border: 1px solid @LINE !important; border-radius: 6px !important;}
[data-baseweb="input"] input, [data-baseweb="base-input"] input {
    color: @INK !important; -webkit-text-fill-color: @INK !important; background-color: @WHITE !important;}
[data-testid="stNumberInput"] button {background-color: @WHITE !important; color: @INK !important; border: none !important;}
div[data-testid="stSlider"] [role="slider"] {background-color: @NAVY !important;}
div[data-testid="stAlert"] > div {background-color: @WHITE !important; border: 1px solid @LINE;}
div[data-testid="stAlert"] * {color: @INK !important;}
[data-testid="stFileUploaderDropzone"] {background-color: @WHITE !important; border: 1px dashed @LINE;}
[data-testid="stFileUploaderDropzone"] * {color: @INK !important;}
[data-testid="stFileUploaderDropzone"] button {background-color: @WHITE !important; border: 1px solid @LINE !important;}

.stTabs [data-baseweb="tab-list"] {gap: 4px; border-bottom: 1px solid @LINE;}
.stTabs [data-baseweb="tab"] {background: transparent; padding: 10px 18px; height: auto; color: @MUTED;}
.stTabs [aria-selected="true"] {color: @NAVY; font-weight: 600;}
.stTabs [data-baseweb="tab-highlight"] {background-color: @NAVY !important;}

.topbar {background: @NAVY; padding: 22px 28px; border-radius: 6px; margin-bottom: 22px;}
.topbar h1 {margin: 0; font-size: 1.7rem; font-weight: 600; color: #fff;}
.topbar p {margin: 4px 0 0; color: #C9D3E0; font-size: .95rem;}

.card {background: @WHITE; border: 1px solid @LINE; border-radius: 6px; padding: 16px 18px; height: 100%;}
.card .l {color: @MUTED; font-size: .85rem;}
.card .v {font-size: 1.7rem; font-weight: 600; line-height: 1.3;}
.card .s {color: @MUTED; font-size: .82rem;}

.panel {background: @WHITE; border: 1px solid @LINE; border-radius: 6px; padding: 20px 22px;}
.panel .k {font-weight: 600; color: @NAVY; margin-bottom: 6px;}
.big {font-size: 3.4rem; font-weight: 600; line-height: 1.1;}
.say {color: @INK; margin: 6px 0 18px; font-size: .98rem;}

.mw {position: relative; padding-top: 6px;}
.meter {display: flex; height: 14px; border-radius: 7px; overflow: hidden;}
.mark {position: absolute; top: 0; width: 4px; height: 26px; background: @NAVY; border-radius: 2px;}
.scale {display: flex; margin-top: 8px; font-size: .8rem; color: @MUTED;}

.fr {margin-bottom: 14px;}
.fh {display: flex; justify-content: space-between; font-size: .93rem; margin-bottom: 4px;}
.fh span {color: @INK;} .fh b {font-weight: 600;}
.track {height: 10px; background: #E5E7EB; border-radius: 5px; overflow: hidden;}
.fill {height: 100%; border-radius: 5px;}

.banner {padding: 12px 16px; border-radius: 6px; font-weight: 500; margin: 14px 0; border: 1px solid; border-left-width: 5px;}
.tip {background: @WHITE; border: 1px solid @LINE; border-left: 5px solid; padding: 12px 16px; border-radius: 6px; margin-bottom: 10px;}
.tip b {display: block;}
.tip span {color: @MUTED; font-size: .9rem;}
.road {border-left: 3px solid @LINE; margin-left: 10px; padding-left: 24px; margin-top: 10px;}
.step {position: relative; background: @WHITE; border: 1px solid @LINE; border-radius: 6px; padding: 14px 18px; margin-bottom: 16px;}
.step::before {content: ""; position: absolute; left: -35px; top: 18px; width: 14px; height: 14px;
               border-radius: 50%; background: @NAVY; border: 3px solid @BG;}
.step h4 {margin: 0; font-size: 1.02rem; color: @NAVY; font-weight: 600;}
.step .when {color: @MUTED; font-size: .82rem; margin-bottom: 6px;}
.step ul {margin: 6px 0 0 18px; padding: 0;}
.step li {font-size: .92rem; margin-bottom: 3px; color: @INK;}
.step .res {margin-top: 10px; padding-top: 8px; border-top: 1px solid @LINE; font-size: .9rem; display: flex; justify-content: space-between;}
.sec {font-size: 1.15rem; font-weight: 600; margin: 24px 0 10px; color: @NAVY;}
.note {color: @MUTED; font-size: .9rem; margin-bottom: 10px;}
.footer {text-align: center; color: @MUTED; margin-top: 40px; font-size: .85rem;}
"""
for k, v in {"@NAVY": NAVY, "@INK": INK, "@MUTED": MUTED, "@LINE": LINE,
             "@BG": BG, "@WHITE": WHITE}.items():
    CSS = CSS.replace(k, v)
st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


@st.cache_resource
def load_bundle():
    return pickle.load(open("models.pkl", "rb"))

try:
    bundle = load_bundle()
except FileNotFoundError:
    st.error("models.pkl not found. Open the terminal in this folder and run:  python train.py")
    st.stop()


def make_X(d):
    X = d[FEATURES].copy()
    X["trend"] = X["G2"] - X["G1"]
    return X

def level(p): return "High" if p >= 60 else "Medium" if p >= 30 else "Low"
def color(p): return RED if p >= 60 else AMBER if p >= 30 else GREEN
def good(pct): return GREEN if pct >= 60 else AMBER if pct >= 40 else RED


# ---------- HEADER ----------
st.markdown("""
<div class="topbar">
  <h1>EduPredict</h1>
  <p>Find out which students may fail the final exam, and what to do about it early.</p>
</div>
""", unsafe_allow_html=True)

# ---------- SIDEBAR ----------
st.sidebar.markdown("### Exam settings")
max_marks = st.sidebar.number_input("Maximum marks of each test", 1, 1000, 20, step=1,
                                    help="Use 20, 25, 50, 100 or any other total.")
pass_pct = st.sidebar.select_slider("Passing percentage", options=PASS_OPTIONS, value=40,
                                    format_func=lambda x: f"{x}%")
pass_marks = max_marks * pass_pct / 100
st.sidebar.caption(f"A student needs {pass_marks:g} out of {max_marks} to pass.")

st.sidebar.markdown("### Student details")
step = 0.5 if max_marks <= 50 else 1.0
g1 = st.sidebar.number_input(f"Marks in Test 1 (out of {max_marks})", 0.0, float(max_marks),
                             float(round(max_marks * 0.6)), step=step, key=f"g1_{max_marks}")
g2 = st.sidebar.number_input(f"Marks in Test 2 (out of {max_marks})", 0.0, float(max_marks),
                             float(round(max_marks * 0.45)), step=step, key=f"g2_{max_marks}")
p1, p2 = g1 / max_marks * 100, g2 / max_marks * 100
st.sidebar.caption(f"Test 1: {p1:.0f}%   |   Test 2: {p2:.0f}%")
absences = st.sidebar.number_input("Days absent", 0, 93, 8)
study_label = st.sidebar.select_slider("Study habit", options=STUDY, value="Medium")
study = STUDY.index(study_label) + 1
fails = st.sidebar.slider("Previous failed subjects", 0, 3, 0)
st.sidebar.caption("The result updates as you change the values.")


def predict(m1, m2, ab, st_, fl):
    """Marks are in the teacher's scale; they are converted to the model's 0-20 scale here."""
    row = pd.DataFrame([[m1 / max_marks * 20, m2 / max_marks * 20, ab, st_, fl]], columns=FEATURES)
    return bundle["models"][pass_pct].predict_proba(make_X(row))[0][1] * 100

def marks_color(pct):
    return GREEN if pct >= pass_pct + 15 else AMBER if pct >= pass_pct else RED

def card(label, value, sub="", col=INK):
    st.markdown(f'<div class="card"><div class="l">{label}</div>'
                f'<div class="v" style="color:{col}">{value}</div>'
                f'<div class="s">{sub}</div></div>', unsafe_allow_html=True)

def meter(p):
    p = max(0, min(100, p))
    return (f'<div class="mw"><div class="meter">'
            f'<div style="width:30%;background:#A7E3C1"></div>'
            f'<div style="width:30%;background:#F7D98B"></div>'
            f'<div style="width:40%;background:#F2A9A3"></div></div>'
            f'<div class="mark" style="left:calc({p}% - 2px)"></div></div>'
            f'<div class="scale"><span style="width:30%">Low (0-30%)</span>'
            f'<span style="width:30%">Medium (30-60%)</span>'
            f'<span style="width:40%">High (60-100%)</span></div>')

def factor(label, pct, text, col=None):
    pct = max(0, min(100, pct))
    col = col or good(pct)
    return (f'<div class="fr"><div class="fh"><span>{label}</span><b>{text}</b></div>'
            f'<div class="track"><div class="fill" style="width:{pct}%;background:{col}"></div></div></div>')

def verdict(p):
    return {"Low": "This student is on track.",
            "Medium": "This student needs monitoring.",
            "High": "This student needs support right away."}[level(p)]

def result_panel(title, p):
    return (f'<div class="panel"><div class="k">{title}</div>'
            f'<div class="big" style="color:{color(p)}">{p:.0f}%</div>'
            f'<div class="say">{verdict(p)} Out of 100 similar students, about {p:.0f} may score '
            f'below {pass_pct}% in the final exam. Risk level: <b>{level(p)}</b>.</div>{meter(p)}</div>')

def style(fig, h=320):
    fig.update_layout(height=h, margin=dict(t=20, b=20, l=20, r=20),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color=INK, family="IBM Plex Sans"))
    return fig


tab1, tabR, tab2, tab3, tab4 = st.tabs(["Result", "Recovery roadmap", "Try improvements",
                                        "Whole class", "About the model"])

prob = predict(g1, g2, absences, study, fails)
change_marks = g2 - g1
change_pct = change_marks / max_marks * 100

# ---------- TAB 1: RESULT ----------
with tab1:
    c1, c2, c3, c4 = st.columns(4)
    with c1: card("Chance of failing", f"{prob:.0f}%", "Based on the details entered", color(prob))
    with c2: card("Risk level", level(prob), "Low, Medium or High", color(prob))
    with c3: card("Change in marks", f"{change_pct:+.0f}%", f"{change_marks:+g} marks (Test 1 to Test 2)",
                  RED if change_marks < 0 else GREEN)
    with c4: card("Passing marks", f"{pass_marks:g}/{max_marks}", f"{pass_pct}% needed to pass")

    if change_marks < 0:
        st.markdown(f'<div class="banner" style="background:#FFFAEB;border-color:{AMBER};color:{AMBER}">'
                    f'Marks are falling: {g1:g} to {g2:g} ({change_pct:+.0f}%). Act before the final exam.</div>',
                    unsafe_allow_html=True)

    st.write("")
    left, right = st.columns(2)
    with left:
        st.markdown(result_panel("Risk of failing the final exam", prob), unsafe_allow_html=True)
    with right:
        att = max(0, 100 - absences * 100 / 30)
        rows = (factor("Test 1 marks", p1, f"{g1:g}/{max_marks} ({p1:.0f}%)", marks_color(p1))
                + factor("Test 2 marks", p2, f"{g2:g}/{max_marks} ({p2:.0f}%)", marks_color(p2))
                + factor("Attendance", att, f"{att:.0f}% ({absences} days absent)")
                + factor("Study habit", study / 4 * 100, f"{study_label} ({study / 4 * 100:.0f}%)")
                + factor("Past record", 100 - fails / 3 * 100, f"{fails} failed ({100 - fails / 3 * 100:.0f}%)"))
        st.markdown(f'<div class="panel"><div class="k">Why this result? (higher bar is better)</div>{rows}</div>',
                    unsafe_allow_html=True)

    st.markdown('<div class="sec">What to do next</div>', unsafe_allow_html=True)
    tips = []
    if change_marks < 0: tips.append((RED, "Important", "Find out why marks dropped",
                                      f"Marks fell by {-change_marks:g} ({-change_pct:.0f}%). Meet the teacher and go through Test 2 mistakes."))
    if absences > 10: tips.append((RED, "Important", "Attend more classes",
                                   f"{absences} days absent is high. Try to stay below 5 days this term."))
    if p2 < pass_pct: tips.append((AMBER, "Soon", "Strengthen the basics",
                                   f"Latest marks ({g2:g}/{max_marks}) are below the pass mark ({pass_marks:g}). Start weekly revision."))
    if study < 2: tips.append((AMBER, "Soon", "Study more regularly",
                               "Aim for at least 5 hours of focused study every week."))
    if fails > 0: tips.append((AMBER, "Soon", "Revise earlier failed subjects",
                               f"{fails} failed subject(s). Ask a teacher or senior for help."))
    if not tips: tips.append((GREEN, "Good", "Keep going", "Everything looks healthy. Continue the current routine."))
    for c, p, t, d in tips:
        st.markdown(f'<div class="tip" style="border-left-color:{c}"><b>{t} '
                    f'<small style="color:{c};font-weight:500">({p})</small></b><span>{d}</span></div>',
                    unsafe_allow_html=True)

# ---------- TAB: RECOVERY ROADMAP ----------
with tabR:
    HOURS = {1: 3, 2: 5, 3: 8, 4: 10}
    goal_marks = min(float(max_marks), max(g1, g2 + 0.10 * max_marks, pass_marks + 0.10 * max_marks))
    goal_study = max(study, 3)
    phase_defs = [("Phase 1: Find the gaps", "Weeks 1-2"),
                  ("Phase 2: Build strength", "Weeks 3-4"),
                  ("Phase 3: Reach the goal", "Weeks 5-6")]
    phases = []
    for i, (title, weeks) in enumerate(phase_defs, 1):
        f = i / 3
        m = round((g2 + (goal_marks - g2) * f) * 2) / 2
        sl = round(study + (goal_study - study) * f)
        phases.append((title, weeks, m, sl, predict(g1, m, absences, sl, fails)))
    final_prob = phases[-1][4]

    st.markdown('<div class="sec">Your plan to bring the risk down</div>', unsafe_allow_html=True)
    student_name = st.text_input("Student name (optional, printed on the PDF)", key="student_name")
    if change_marks < 0:
        msg = (f"Marks fell by {-change_pct:.0f}% ({g1:g} to {g2:g}). To cover this drop, score at least "
               f"{goal_marks:g}/{max_marks} ({goal_marks / max_marks * 100:.0f}%) in the next test.")
        c_, bg_ = AMBER, "#FFFAEB"
    elif prob >= 30:
        msg = (f"Marks have not fallen, but the risk is {level(prob).lower()}. "
               f"Aim for {goal_marks:g}/{max_marks} in the next test to be safe.")
        c_, bg_ = AMBER, "#FFFAEB"
    else:
        msg = "The student is on track. This plan keeps the progress steady."
        c_, bg_ = GREEN, "#ECFDF3"
    st.markdown(f'<div class="banner" style="background:{bg_};border-color:{c_};color:{c_}">{msg}</div>',
                unsafe_allow_html=True)

    r1, r2, r3 = st.columns(3)
    with r1: card("Risk now", f"{prob:.0f}%", level(prob), color(prob))
    with r2: card("Expected risk after 6 weeks", f"{final_prob:.0f}%", f"If every step is followed", color(final_prob))
    with r3: card("Marks needed in next test", f"{goal_marks:g}/{max_marks}",
                  f"{goal_marks / max_marks * 100:.0f}% (pass mark is {pass_marks:g})")

    xs = ["Now", "Weeks 1-2", "Weeks 3-4", "Weeks 5-6"]
    ys = [prob] + [p[4] for p in phases]
    fig = go.Figure(go.Scatter(x=xs, y=ys, mode="lines+markers+text", text=[f"{v:.0f}%" for v in ys],
                               textposition="top center", line=dict(color=NAVY, width=3),
                               marker=dict(size=11, color=[color(v) for v in ys])))
    fig.update_yaxes(range=[0, 105], gridcolor="#E5E7EB", ticksuffix="%", title="Chance of failing")
    st.plotly_chart(style(fig, 280), width="stretch")

    attend = ("Attend every class from now on. " if absences > 5 else "Keep attendance regular. ")
    steps_html, plan_items = "", []
    for idx, (title, weeks, m, sl, r) in enumerate(phases, 1):
        if idx == 1:
            items = [("Meet your teacher and go through the mistakes in Test 2." if change_marks < 0
                      else "Meet your teacher and list the topics you find difficult."),
                     attend.strip(),
                     f"Study about {HOURS[sl]} hours per week ({STUDY[sl - 1].lower()} study habit)."]
        elif idx == 2:
            items = ["Revise one weak topic every two days and solve 10 practice questions on it.",
                     "Take a short test every week and note the mistakes.",
                     f"Study about {HOURS[sl]} hours per week."]
            if fails > 0:
                items.append("Revise topics of the earlier failed subject(s) with a mentor or senior.")
        else:
            items = ["Solve two full practice papers in exam time.",
                     "Ask the teacher to check them and fix the repeated mistakes.",
                     f"Keep studying about {HOURS[sl]} hours per week until the exam."]
        lis = "".join(f"<li>{t}</li>" for t in items)
        plan_items.append((title, weeks, items, m, r))
        steps_html += (f'<div class="step"><h4>{title}</h4><div class="when">{weeks}</div><ul>{lis}</ul>'
                       f'<div class="res"><span>Target marks: <b>{m:g}/{max_marks} ({m / max_marks * 100:.0f}%)</b></span>'
                       f'<span>Estimated risk: <b style="color:{color(r)}">{r:.0f}%</b></span></div></div>')
    st.markdown(f'<div class="sec">Step by step</div><div class="road">{steps_html}</div>', unsafe_allow_html=True)

    st.markdown('<div class="note">Estimated risks come from the model. They assume the targets are met and no more '
                'classes are missed. They are guidance, not a guarantee.</div>', unsafe_allow_html=True)
    try:
        from roadmap_pdf import build_pdf
        pdf_bytes = build_pdf(student_name, prob, final_prob, goal_marks, max_marks, pass_marks, pass_pct,
                              msg, c_, bg_, [("Now", prob)] + [(p[1], p[4]) for p in phases], plan_items)
        st.download_button("Download roadmap (PDF)", pdf_bytes, "recovery_roadmap.pdf", "application/pdf")
    except ImportError:
        st.info("To enable the PDF download: put roadmap_pdf.py in this folder, run  pip install reportlab  "
                "in the terminal, then restart the app.")

# ---------- TAB 2: WHAT-IF ----------
with tab2:
    st.markdown('<div class="sec">What if the student improves?</div>', unsafe_allow_html=True)
    st.markdown('<div class="note">Change these three things and see how the chance of failing changes.</div>',
                unsafe_allow_html=True)
    a, b, c = st.columns(3)
    n_abs = a.slider("Days absent", 0, 93, int(absences), key="wi_abs")
    n_label = b.select_slider("Study habit", options=STUDY, value=study_label, key="wi_study")
    n_g2 = c.slider(f"Marks in next test (out of {max_marks})", 0.0, float(max_marks), float(g2),
                    step=step, key=f"wi_g2_{max_marks}")
    new_prob = predict(g1, n_g2, n_abs, STUDY.index(n_label) + 1, fails)

    st.write("")
    q1, q2 = st.columns(2)
    with q1: st.markdown(result_panel("Now", prob), unsafe_allow_html=True)
    with q2: st.markdown(result_panel("After the changes", new_prob), unsafe_allow_html=True)

    diff = new_prob - prob
    if diff < -0.5:
        msg, c_, bg_ = f"Risk goes down by {-diff:.0f} percentage points ({prob:.0f}% to {new_prob:.0f}%).", GREEN, "#ECFDF3"
    elif diff > 0.5:
        msg, c_, bg_ = f"Risk goes up by {diff:.0f} percentage points ({prob:.0f}% to {new_prob:.0f}%).", RED, "#FEF3F2"
    else:
        msg, c_, bg_ = "These changes do not affect the risk. Try changing something else.", MUTED, WHITE
    st.markdown(f'<div class="banner" style="background:{bg_};border-color:{c_};color:{c_}">{msg}</div>',
                unsafe_allow_html=True)

# ---------- TAB 3: WHOLE CLASS ----------
with tab3:
    st.markdown('<div class="sec">Check a whole class at once</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="note">Upload a CSV with these columns: G1, G2, absences, studytime (1 to 4), failures (0 to 3). '
                f'G1 and G2 are the marks of Test 1 and Test 2, out of <b>{max_marks}</b> (set in the sidebar). '
                f'The pass mark used is {pass_pct}%.</div>', unsafe_allow_html=True)
    base = pd.DataFrame({"name": ["Aman", "Riya", "Karan", "Sneha", "Rohit"],
                         "G1": [14, 8, 16, 11, 6], "G2": [9, 7, 17, 12, 4],
                         "absences": [15, 20, 2, 6, 30], "studytime": [1, 2, 3, 2, 1],
                         "failures": [1, 2, 0, 0, 3]})
    sample = base.copy()
    sample["G1"] = (base["G1"] / 20 * max_marks).round(1)
    sample["G2"] = (base["G2"] / 20 * max_marks).round(1)
    st.download_button(f"Download sample CSV (out of {max_marks})", sample.to_csv(index=False), "sample_students.csv")
    file = st.file_uploader("Upload class CSV", type="csv")
    df = pd.read_csv(file) if file else sample
    if not file: st.info("Showing sample data. Upload your own file to check a real class.")

    missing = [x for x in FEATURES if x not in df.columns]
    if missing:
        st.error(f"Missing columns: {', '.join(missing)}")
    else:
        over = int(((df["G1"] > max_marks) | (df["G2"] > max_marks)).sum())
        if over:
            st.warning(f"{over} row(s) have marks above {max_marks}. Check the 'Maximum marks' setting in the sidebar.")
        d = df.copy()
        d["G1"] = d["G1"].clip(0, max_marks) / max_marks * 20
        d["G2"] = d["G2"].clip(0, max_marks) / max_marks * 20
        res = df.copy()
        res["Chance of failing (%)"] = (bundle["models"][pass_pct].predict_proba(make_X(d))[:, 1] * 100).round(0)
        res["Risk level"] = res["Chance of failing (%)"].apply(level)
        n = len(res)
        hi = int((res["Risk level"] == "High").sum())
        me = int((res["Risk level"] == "Medium").sum())
        lo = int((res["Risk level"] == "Low").sum())
        k1, k2, k3, k4 = st.columns(4)
        with k1: card("Total students", n)
        with k2: card("High risk", hi, f"{hi / n * 100:.0f}% of class", RED)
        with k3: card("Medium risk", me, f"{me / n * 100:.0f}% of class", AMBER)
        with k4: card("Low risk", lo, f"{lo / n * 100:.0f}% of class", GREEN)

        st.write("")
        donut = go.Figure(go.Pie(labels=["Low", "Medium", "High"], values=[lo, me, hi], hole=0.55,
                                 marker_colors=[GREEN, AMBER, RED], textinfo="percent+label", sort=False))
        donut.update_layout(showlegend=False)
        st.plotly_chart(style(donut, 320), width="stretch")

        st.markdown('<div class="sec">Students sorted by risk</div>', unsafe_allow_html=True)
        st.dataframe(res.sort_values("Chance of failing (%)", ascending=False), width="stretch", hide_index=True,
                     column_config={"Chance of failing (%)": st.column_config.ProgressColumn(
                         "Chance of failing", min_value=0, max_value=100, format="%d%%")})
        st.download_button("Download results", res.to_csv(index=False), "results.csv")

# ---------- TAB 4: ABOUT ----------
with tab4:
    mt = bundle["metrics"][pass_pct]
    st.markdown('<div class="sec">How does it work?</div>', unsafe_allow_html=True)
    s1, s2, s3 = st.columns(3)
    with s1: card("1. You enter details", "Marks, absences, study habit, past failures")
    with s2: card("2. The model compares", f"It checks them against {bundle['n_records']} real student records")
    with s3: card("3. You get a risk", "A percentage chance of failing, with advice")

    st.markdown(f'<div class="sec">How reliable is it? (pass mark {pass_pct}%)</div>', unsafe_allow_html=True)
    st.markdown('<div class="note">Tested on students the model had not seen while learning.</div>',
                unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    with m1: card("Correct predictions", f"{mt['accuracy'] * 100:.0f}%", "Pass or fail called correctly")
    with m2: card("Failing students caught", f"{mt['recall'] * 100:.0f}%", "Of those who really failed")
    with m3: card("Alerts that were right", f"{mt['precision'] * 100:.0f}%", "Of students flagged as failing")
    with m4: card("Ranking quality (AUC)", f"{mt['auc']:.2f}", "1.00 is perfect, 0.50 is a guess")

    st.markdown('<div class="sec">Which details matter most?</div>', unsafe_allow_html=True)
    imp = pd.Series(bundle["importance"]).sort_values(ascending=False)
    rows = "".join(factor(NAMES[k], v * 100, f"{v * 100:.0f}%", NAVY) for k, v in imp.items())
    st.markdown(f'<div class="panel">{rows}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="note" style="margin-top:12px">Method: calibrated Random Forest. Data: UCI Student '
                f'Performance dataset ({bundle["n_records"]} records). Marks of any scale are converted to '
                f'percentages before prediction. This tool supports teachers and does not replace their judgement.</div>',
                unsafe_allow_html=True)

st.markdown('<div class="footer">Team SRJ-0055 | Srujan Hackathon 2026 | AI-03 Student Performance Prediction</div>',
            unsafe_allow_html=True)
