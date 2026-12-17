import streamlit as st
import pandas as pd

from database import create_tables, get_connection
from seed_data import insert_dummy_records
from pensioner_service import get_pensioner_by_ppo, get_all_pensioners
from verification_service import verify_certificate
from certificate_service import get_certificate_history, get_all_certificates
from gemini_service import explain_rejection, generate_pension_guidance
from notification_service import (
    generate_whatsapp_message, generate_success_message
)
from email_service import send_pension_email

st.set_page_config(
    page_title="Life Certificate Assistance",
    page_icon="🪪",
    layout="wide"
)

create_tables()

# ---------------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------------
# Palette: ink navy #17324D, deep teal #1F6F78, saffron #E3A008,
# paper #F4F6F8, success #2E7D4F, alert #B3392F
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500;6..72,600&family=Public+Sans:wght@400;500;600&display=swap');

    :root {
        --ink: #17324D;
        --teal: #1F6F78;
        --saffron: #E3A008;
        --paper: #F4F6F8;
        --line: #DCE2E8;
        --ok: #2E7D4F;
        --bad: #B3392F;
    }

    html, body, [class*="css"], .stApp {
        font-family: 'Public Sans', system-ui, sans-serif;
    }
    .stApp { background: var(--paper); }

    /* Hide default Streamlit chrome */
    #MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
    .block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1180px; }

    h1, h2, h3 {
        font-family: 'Newsreader', Georgia, serif !important;
        color: var(--ink);
        letter-spacing: -0.01em;
    }

    /* Hero */
    .hero {
        background: linear-gradient(120deg, var(--ink) 0%, #21506B 60%, var(--teal) 100%);
        border-radius: 18px;
        padding: 2rem 2.2rem;
        color: #fff;
        margin-bottom: 1rem;
        border-bottom: 5px solid var(--saffron);
    }
    .hero h1 {
        color: #fff;
        font-size: 2.3rem;
        margin: 0 0 .35rem 0;
        line-height: 1.15;
    }
    .hero p { margin: 0; color: #D6E3EC; font-size: 1.02rem; max-width: 60ch; }

    /* Disclaimer strip */
    .notice {
        background: #FFF6DD;
        border: 1px solid #F0D58A;
        border-left: 5px solid var(--saffron);
        color: #5C4500;
        padding: .7rem 1rem;
        border-radius: 10px;
        font-size: .9rem;
        margin-bottom: 1.4rem;
    }

    /* Section titles */
    .section-title {
        font-family: 'Newsreader', Georgia, serif;
        font-size: 1.6rem;
        color: var(--ink);
        margin: .4rem 0 .2rem 0;
    }
    .section-sub { color: #5B6B7A; margin-bottom: 1rem; }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: #fff;
        border: 1px solid var(--line);
        border-top: 4px solid var(--teal);
        border-radius: 12px;
        padding: 1rem 1.1rem;
    }
    div[data-testid="stMetricLabel"] p { color: #5B6B7A; font-weight: 500; }
    div[data-testid="stMetricValue"] {
        font-family: 'Newsreader', Georgia, serif;
        color: var(--ink);
    }

    /* Panels for forms and containers */
    div[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #fff;
        border: 1px solid var(--line) !important;
        border-radius: 14px;
    }

    /* Profile card */
    .profile {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 1.1rem 1.3rem;
        margin: .6rem 0 1.1rem 0;
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
        gap: .9rem 1.5rem;
    }
    .profile .label { color: #6B7B8A; font-size: .78rem; margin-bottom: 2px; }
    .profile .value { color: var(--ink); font-weight: 600; font-size: 1.02rem; }

    /* Outcome banners */
    .outcome {
        border-radius: 12px;
        padding: 1rem 1.2rem;
        margin: 1rem 0 .6rem 0;
        border: 1px solid;
    }
    .outcome.bad { background: #FCEDEB; border-color: #E9B8B3; color: #7A241D; }
    .outcome.ok  { background: #E8F4EC; border-color: #A9D3B8; color: #1D5736; }
    .outcome .head { font-weight: 600; font-size: 1.05rem; margin-bottom: 2px; }

    /* Buttons */
    .stButton > button, div[data-testid="stFormSubmitButton"] > button {
        background: var(--ink);
        color: #fff;
        border: none;
        border-radius: 10px;
        padding: .55rem 1.3rem;
        font-weight: 600;
        transition: background .15s ease;
    }
    .stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
        background: var(--teal);
        color: #fff;
    }
    .stButton > button:focus-visible, div[data-testid="stFormSubmitButton"] > button:focus-visible {
        outline: 3px solid var(--saffron);
        outline-offset: 2px;
    }

    /* Inputs */
    .stTextInput input, .stTextArea textarea {
        border-radius: 10px;
        border: 1px solid #C5CED8;
        background: #fff;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: var(--teal);
        box-shadow: 0 0 0 2px rgba(31,111,120,.2);
    }

    /* Sidebar */
    section[data-testid="stSidebar"] { background: var(--ink); }
    section[data-testid="stSidebar"] * { color: #E7EEF4; }
    section[data-testid="stSidebar"] .brand {
        font-family: 'Newsreader', Georgia, serif;
        font-size: 1.35rem;
        color: #fff;
        margin-bottom: .2rem;
    }
    section[data-testid="stSidebar"] .brand-sub { color: #9FB6C8; font-size: .82rem; margin-bottom: 1.2rem; }
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        padding: .45rem .7rem;
        border-radius: 8px;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background: rgba(255,255,255,.08);
    }

    /* Tables */
    div[data-testid="stDataFrame"] {
        border: 1px solid var(--line);
        border-radius: 12px;
        overflow: hidden;
    }

    .footer {
        text-align: center;
        color: #7A8896;
        font-size: .82rem;
        padding-top: 1rem;
    }

    @media (max-width: 700px) {
        .hero { padding: 1.4rem 1.2rem; }
        .hero h1 { font-size: 1.7rem; }
    }
    @media (prefers-reduced-motion: reduce) {
        * { transition: none !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def section(title, subtitle=""):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="section-sub">{subtitle}</div>', unsafe_allow_html=True)


def profile_card(person):
    st.markdown(
        f"""
        <div class="profile">
            <div><div class="label">Pensioner</div><div class="value">{person["name"]}</div></div>
            <div><div class="label">Registered PPO</div><div class="value">{person["ppo_number"]}</div></div>
            <div><div class="label">Bank</div><div class="value">{person["bank_name"]}</div></div>
            <div><div class="label">Registered IFSC</div><div class="value">{person["ifsc"]}</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def with_status_icons(df):
    df = df.copy()
    if "status" in df.columns:
        icons = {"APPROVED": "✅ APPROVED", "REJECTED": "❌ REJECTED"}
        df["status"] = df["status"].map(lambda s: icons.get(s, s))
    return df


# ---------------------------------------------------------------------------
# Header + sidebar
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <h1>Life Certificate Assistance</h1>
        <p>Submit a certificate, see exactly why it was rejected, and get plain-language
        help with the next step.</p>
    </div>
    <div class="notice">
        <strong>Demo only.</strong> This is not an official government or bank portal.
        Local demo verification is not official pension approval.
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown('<div class="brand">🪪 Life Certificate</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="brand-sub">Streamlit · SQLite · Google Gen AI</div>',
        unsafe_allow_html=True,
    )
    menu = st.radio(
        "Choose an operation",
        [
            "Dashboard",
            "Submit / Resubmit Certificate",
            "AI Rejection Explanation",
            "AI Pension Chatbot",
            "Certificate History",
            "Pensioner Records"
        ],
        label_visibility="collapsed",
    )

# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------
if menu == "Dashboard":
    section("Dashboard", "A snapshot of pensioners and certificate submissions.")
    connection = get_connection()
    pensioners_df = pd.read_sql_query("SELECT * FROM pensioners", connection)
    certificates_df = pd.read_sql_query("SELECT * FROM life_certificates", connection)
    connection.close()

    total_pensioners = len(pensioners_df)
    total_submissions = len(certificates_df)
    approved = 0
    rejected = 0

    if not certificates_df.empty:
        approved = int((certificates_df["status"] == "APPROVED").sum())
        rejected = int((certificates_df["status"] == "REJECTED").sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pensioners", total_pensioners)
    c2.metric("Submissions", total_submissions)
    c3.metric("Demo approved", approved)
    c4.metric("Rejected", rejected)

    st.write("")
    left, right = st.columns([3, 2], gap="large")

    with left:
        section("Recent submissions")
        if certificates_df.empty:
            st.info("No submissions yet. Open “Submit / Resubmit Certificate” to add the first one.")
        else:
            st.dataframe(
                with_status_icons(certificates_df.tail(10)),
                use_container_width=True,
                hide_index=True
            )

    with right:
        section("Outcomes")
        if certificates_df.empty:
            st.caption("The chart appears after the first submission.")
        else:
            counts = certificates_df["status"].value_counts().rename("Submissions")
            st.bar_chart(counts, color="#1F6F78")

# ---------------------------------------------------------------------------
# Submit / Resubmit
# ---------------------------------------------------------------------------
elif menu == "Submit / Resubmit Certificate":
    section("Submit a life certificate", "Start by finding the pensioner’s registered record.")

    with st.container(border=True):
        look1, look2 = st.columns([4, 1], vertical_alignment="bottom")
        ppo_lookup = look1.text_input("Registered PPO number")
        find_clicked = look2.button("Find pensioner", use_container_width=True)

    if find_clicked:
        found = get_pensioner_by_ppo(ppo_lookup)
        if found:
            st.session_state["selected_pensioner"] = found
            st.session_state.pop("submit_outcome", None)
            st.success("Demo pensioner record found.")
        else:
            st.session_state.pop("selected_pensioner", None)
            st.session_state.pop("submit_outcome", None)
            st.error("No matching demo record. Check the PPO number and try again.")

    person = st.session_state.get("selected_pensioner")

    if person:
        profile_card(person)

        with st.form("life_certificate_form"):
            st.markdown("**Details to submit**")
            f1, f2, f3 = st.columns(3)
            entered_ppo = f1.text_input("PPO number to submit", value=person["ppo_number"])
            entered_account = f2.text_input("Bank account number", value=person["account_number"])
            entered_ifsc = f3.text_input("IFSC code", value=person["ifsc"])

            submitted = st.form_submit_button("Submit life certificate")

        if submitted:
            if not entered_ppo.strip():
                st.error("Enter the PPO number.")
            elif not entered_account.strip():
                st.error("Enter the bank account number.")
            elif not entered_ifsc.strip():
                st.error("Enter the IFSC code.")
            else:
                result = verify_certificate(
                    person,
                    entered_ppo,
                    entered_account,
                    entered_ifsc
                )
                st.session_state["last_result"] = result
                st.session_state["last_person"] = person
                st.session_state["submit_outcome"] = result

        # The outcome is rendered from session state, outside the form, so the
        # email button below keeps working after Streamlit reruns the script.
        outcome = st.session_state.get("submit_outcome")
        if outcome:
            if outcome["status"] == "REJECTED":
                st.markdown(
                    f"""
                    <div class="outcome bad">
                        <div class="head">Submission rejected</div>
                        {outcome["reason"]}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                tab_wa, tab_mail = st.tabs(["WhatsApp preview", "Email notification"])

                with tab_wa:
                    wa_text = generate_whatsapp_message(
                        person["name"],
                        outcome["certificate_id"],
                        outcome["reason"]
                    )
                    st.code(wa_text, language=None)

                with tab_mail:
                    st.write(f"Send the rejection notice to **{person['email']}**.")
                    if st.button("Send email notification"):
                        ok, message = send_pension_email(
                            person["email"],
                            person["name"],
                            outcome["certificate_id"],
                            outcome["reason"]
                        )
                        if ok:
                            st.success(message)
                        else:
                            st.error(message)
            else:
                st.markdown(
                    """
                    <div class="outcome ok">
                        <div class="head">Local demo checks passed</div>
                        This is a demo result, not an official approval.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.info(
                    generate_success_message(
                        person["name"],
                        outcome["certificate_id"]
                    )
                )

# ---------------------------------------------------------------------------
# AI rejection explanation
# ---------------------------------------------------------------------------
elif menu == "AI Rejection Explanation":
    section("Explain a rejection", "Gemini turns the rejection reason into clear next steps.")
    result = st.session_state.get("last_result")
    person = st.session_state.get("last_person")

    if result and person and result["status"] == "REJECTED":
        profile_card(person)
        st.markdown(
            f"""
            <div class="outcome bad">
                <div class="head">Rejection reason</div>
                {result["reason"]}
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("Explain this rejection"):
            with st.spinner("Gemini is preparing an explanation..."):
                try:
                    answer = explain_rejection(
                        person["name"],
                        result["reason"]
                    )
                    with st.container(border=True):
                        st.markdown(answer)
                except Exception as error:
                    st.error(f"Gemini request failed: {error}")
    else:
        st.info(
            "No rejected submission to explain yet. Submit a certificate that the "
            "demo rules reject, then come back here."
        )

# ---------------------------------------------------------------------------
# AI chatbot
# ---------------------------------------------------------------------------
elif menu == "AI Pension Chatbot":
    section("Ask the pension guide", "General questions about life certificates, answered by Gemini.")

    suggestions = [
        "Who needs to submit a life certificate?",
        "What documents do I need?",
        "What if my IFSC code is wrong?",
    ]

    def use_suggestion(text):
        st.session_state["chat_question"] = text

    cols = st.columns(len(suggestions))
    for col, text in zip(cols, suggestions):
        col.button(text, on_click=use_suggestion, args=(text,), use_container_width=True)

    question = st.text_area(
        "Your question",
        key="chat_question",
        height=120,
        placeholder="For example: How often must I submit a life certificate?"
    )

    if st.button("Get answer"):
        if not question.strip():
            st.warning("Enter a question first.")
        else:
            with st.spinner("Waiting for Gemini..."):
                try:
                    answer = generate_pension_guidance(question)
                    with st.container(border=True):
                        st.markdown(answer)
                except Exception as error:
                    st.error(f"Gemini request failed: {error}")

# ---------------------------------------------------------------------------
# Certificate history
# ---------------------------------------------------------------------------
elif menu == "Certificate History":
    section("Submission history", "Look up every certificate submitted under a PPO number.")

    with st.container(border=True):
        h1, h2 = st.columns([4, 1], vertical_alignment="bottom")
        history_ppo = h1.text_input("Registered PPO number")
        view_clicked = h2.button("View history", use_container_width=True)

    if view_clicked:
        person = get_pensioner_by_ppo(history_ppo)
        if not person:
            st.error("No pensioner found for that PPO number.")
        else:
            profile_card(person)
            records = get_certificate_history(person["pensioner_id"])
            if records:
                st.dataframe(
                    with_status_icons(pd.DataFrame(records)),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("This pensioner has no submissions yet.")

# ---------------------------------------------------------------------------
# Pensioner records
# ---------------------------------------------------------------------------
elif menu == "Pensioner Records":
    section("Registered pensioners", "Demo records. Account numbers are masked.")
    records = get_all_pensioners()

    if records:
        df = pd.DataFrame(records)
        df["account_number"] = df["account_number"].apply(
            lambda value: "XXXX" + str(value)[-4:]
        )
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No pensioner records found.")

st.markdown(
    '<div class="footer">Life Certificate Assistance · Educational demonstration</div>',
    unsafe_allow_html=True,
)
