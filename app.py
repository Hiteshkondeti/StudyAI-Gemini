import streamlit as st
from google import genai
import pandas as pd
import json
import time
from datetime import date
from urllib.parse import quote_plus
import cv2
import numpy as np

st.set_page_config(
    page_title="StudyAI - Learn Smarter",
    page_icon="🎓",
    layout="wide"
)

# ==========================================
# NEW THEME AND DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background: #F5F3FF;
    color: #172033;
}

[data-testid="stHeader"] {
    background: #F5F3FF;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#312E81,#6D28D9);
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] label {
    color: white !important;
}

[data-testid="stMain"] p,
[data-testid="stMain"] label,
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] h4 {
    color: #172033 !important;
}

[data-testid="stMain"] label p {
    color: #172033 !important;
    font-weight: 600;
}

[data-testid="stMain"] [data-testid="stRadio"] p {
    color: #172033 !important;
    font-size: 16px;
}

[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #172033 !important;
    border: 1px solid #C4B5FD;
    border-radius: 10px;
}

[data-baseweb="select"] span,
[data-baseweb="select"] svg {
    color: #172033 !important;
}

input, textarea {
    background-color: white !important;
    color: #172033 !important;
}

[data-testid="stMetric"] {
    background: white;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #DDD6FE;
    box-shadow: 0 4px 12px #DDD6FE;
}

[data-testid="stMetricValue"] {
    color: #6D28D9 !important;
}

[data-testid="stMetricLabel"] p {
    color: #172033 !important;
}

[data-testid="stForm"] {
    background: white;
    padding: 25px;
    border-radius: 16px;
    border: 1px solid #DDD6FE;
}

.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(90deg,#4F46E5,#9333EA);
    color: white !important;
    border: none;
    border-radius: 10px;
    font-weight: bold;
    min-height: 42px;
}

.stButton > button p,
.stDownloadButton > button p,
[data-testid="stFormSubmitButton"] button p {
    color: white !important;
}

.banner {
    background: linear-gradient(90deg,#4F46E5,#9333EA);
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 25px;
}

.banner h1,
.banner p {
    color: white !important;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "login": False,
    "name": "",
    "score": 0,
    "xp": 0,
    "quizzes": 0,
    "history": [],
    "weak": [],
    "strong": [],
    "questions": [],
    "battle": [],
    "study_time": 0,
    "start_time": None,
    "battle_start": 0,
    "materials": "",
    "schedule": "",
    "challenge": "",
    "concept_map": "",
    "daily_challenge": "",
    "report": "",
    "quiz_id": 0,
    "battle_id": 0,
    "submitted": False,
    "quiz_result": [],
    "quiz_context": "",
    "quiz_subject": "",
    "battle_result": "",
    "code_feedback": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

s = st.session_state

# ==========================================
# LOGIN PAGE
# ==========================================

if not s.login:

    st.markdown("""
    <div class="banner">
        <h1>🎓 StudyAI - Learn Smarter</h1>
        <p>Advanced Online Learning Management System
        and Student Engagement System</p>
    </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.subheader("🔐 Student Login")

        name = st.text_input("Student Name")

        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login", use_container_width=True):

            if name.strip() and password:

                s.name = name.strip()
                s.login = True
                st.rerun()

            else:
                st.warning("Enter your name and password.")

        st.caption("Demo login: Enter any name and password.")

    st.stop()

# ==========================================
# GEMINI API CONNECTION
# ==========================================

st.sidebar.title("🎓 StudyAI")
st.sidebar.write("Welcome, " + s.name)

try:
    api_key = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    api_key = ""

if not api_key:

    api_key = st.sidebar.text_input(
        "Gemini API Key",
        type="password"
    )

model = st.sidebar.text_input(
    "Gemini Model",
    value="gemini-3.5-flash-lite"
)

def ask_ai(prompt):

    if not api_key:
        st.error("Please enter your Gemini API key.")
        return ""

    try:

        client = genai.Client(
            api_key=api_key.strip()
        )

        response = client.models.generate_content(
            model=model.strip(),
            contents=prompt
        )

        return response.text or ""

    except Exception as e:

        st.error("Gemini API Error: " + str(e))
        return ""

if st.sidebar.button("Test API Connection"):

    response = ask_ai("Reply with Connection Successful")

    if response:
        st.sidebar.success("Gemini AI Connected")

# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Module 1 - Diagnostic Assessment",
        "Module 2 - Personalized Learning",
        "Module 3 - Game Arena",
        "Module 4 - Attention and Scheduling"
    ]
)

st.sidebar.divider()

st.sidebar.subheader("Student Profile")

field = st.sidebar.selectbox(
    "Your Field",
    [
        "Engineering",
        "Medical and Healthcare",
        "Commerce and Business",
        "Arts and Humanities",
        "Science and Research",
        "Law and Legal Studies"
    ]
)

branch = st.sidebar.text_input(
    "Branch",
    "CSE"
)

subject = st.sidebar.text_input(
    "Subject",
    "Data Structures"
)

chapter = st.sidebar.text_input(
    "Chapter",
    "Arrays"
)

context = f"""
Field: {field}
Branch: {branch}
Subject: {subject}
Chapter: {chapter}
"""

if st.sidebar.button("Logout"):

    st.session_state.clear()
    st.rerun()

# ==========================================
# AI QUESTION GENERATOR
# ==========================================

def generate_quiz(count, difficulty):

    prompt = f"""
    Generate exactly {count} multiple choice questions.

    {context}

    Difficulty: {difficulty}

    Return only a valid JSON array.

    Each question must follow this format:

    {{
        "question": "Question text",
        "options": ["A", "B", "C", "D"],
        "answer": 0,
        "topic": "Concept name",
        "explanation": "Answer explanation"
    }}

    The answer must be the correct option index
    from 0 to 3.

    Provide accurate and educational questions.
    Do not include markdown formatting.
    """

    result = ask_ai(prompt)

    if not result:
        return []

    try:

        result = result.replace("```json", "")
        result = result.replace("```", "").strip()

        questions = json.loads(result)

        if not isinstance(questions, list):
            raise ValueError("Invalid question list")

        if len(questions) != count:
            raise ValueError("Incorrect question count")

        for q in questions:

            if not all(k in q for k in [
                "question", "options", "answer",
                "topic", "explanation"
            ]):
                raise ValueError("Missing question data")

            if len(q["options"]) != 4:
                raise ValueError("Invalid options")

            if type(q["answer"]) is not int:
                raise ValueError("Invalid answer")

            if q["answer"] not in range(4):
                raise ValueError("Invalid answer index")

        return questions

    except Exception:

        st.error("Invalid AI response. Generate again.")
        return []

# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.markdown("""
    <div class="banner">
        <h1>🚀 StudyAI Dashboard</h1>
        <p>Personalized Learning | Smart Preparation |
        Better Performance</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Welcome, " + s.name)

    a, b, c, d = st.columns(4)

    a.metric("Latest Assessment", f"{s.score}%")
    b.metric("Quizzes Completed", s.quizzes)
    c.metric("Study Time", f"{s.study_time} min")
    d.metric("Reward Points", f"{s.xp} XP")

    st.subheader("📊 Student Performance Analysis")

    if s.history:

        df = pd.DataFrame(s.history)

        st.line_chart(
            df.set_index("Attempt")["Score"],
            color="#7C3AED"
        )

        st.dataframe(
            df,
            use_container_width=True
        )

        st.download_button(
            "Download Performance Report",
            df.to_csv(index=False),
            "performance.csv",
            "text/csv"
        )

    else:

        st.info(
            "Complete your first diagnostic assessment."
        )

    left, right = st.columns(2)

    with left:

        st.subheader("⚠️ Weak Concepts")

        if s.weak:

            for topic in s.weak:
                st.error(topic)

        else:
            st.info("No weak concepts recorded.")

    with right:

        st.subheader("🏆 Strong Concepts")

        if s.strong:

            for topic in s.strong:
                st.success(topic)

        else:
            st.info("Complete an assessment.")

    st.subheader("🎯 Exam Readiness Estimate")

    st.progress(s.score / 100)

    if s.quizzes == 0:

        st.info("Assessment required.")

    elif s.score >= 80:

        st.success("Excellent preparation")

    elif s.score >= 50:

        st.warning("Moderate preparation. Revise weak topics.")

    else:

        st.error("More preparation required.")

    st.caption(
        "Readiness is estimated from the latest quiz score."
    )

    st.subheader("📚 Recommended Learning")

    if s.weak:
        st.info("Prioritize: " + ", ".join(s.weak))
    else:
        st.info("Start learning: " + chapter)

# ==========================================
# MODULE 1 - DIAGNOSTIC ASSESSMENT
# ==========================================

elif page == "Module 1 - Diagnostic Assessment":

    st.title("📝 Diagnostic Assessment Module")

    st.write(
        "Generate real-time AI questions for your chapter."
    )

    a, b = st.columns(2)

    count = a.selectbox(
        "Number of Questions",
        [5, 10, 15, 20]
    )

    difficulty = b.selectbox(
        "Difficulty",
        ["Easy", "Medium", "Hard"]
    )

    if st.button("Generate AI Assessment"):

        with st.spinner("Gemini AI is generating questions..."):

            questions = generate_quiz(
                count,
                difficulty
            )

            if questions:

                s.questions = questions
                s.quiz_id += 1
                s.submitted = False
                s.quiz_result = []
                s.quiz_context = context
                s.quiz_subject = subject

    questions = s.questions

    if questions:

        st.caption(s.quiz_context)

        with st.form("assessment"):

            answers = []

            for i, q in enumerate(questions):

                st.markdown(
                    f"**{i+1}. {q['question']}**"
                )

                answer = st.radio(
                    "Select Answer",
                    range(4),
                    format_func=lambda x, opts=q["options"]: opts[x],
                    index=None,
                    key=f"quiz_{s.quiz_id}_{i}",
                    disabled=s.submitted
                )

                answers.append(answer)

                st.divider()

            submit = st.form_submit_button(
                "Submit Assessment",
                disabled=s.submitted
            )

        if submit and not s.submitted:

            if None in answers:

                st.warning("Please answer all questions.")

            else:

                correct = 0
                topic_results = {}
                results = []

                for i, q in enumerate(questions):

                    topic = q["topic"]

                    passed = answers[i] == q["answer"]

                    topic_results.setdefault(
                        topic, []
                    ).append(passed)

                    if passed:
                        correct += 1

                    results.append({
                        "question": q["question"],
                        "passed": passed,
                        "answer": q["options"][q["answer"]],
                        "explanation": q["explanation"]
                    })

                score = round(
                    correct / len(questions) * 100
                )

                s.weak = [
                    t for t, r in topic_results.items()
                    if sum(r) / len(r) < 0.7
                ]

                s.strong = [
                    t for t, r in topic_results.items()
                    if sum(r) / len(r) >= 0.7
                ]

                s.score = score
                s.quizzes += 1
                s.xp += correct * 10

                s.history.append({
                    "Attempt": s.quizzes,
                    "Subject": s.quiz_subject,
                    "Score": score
                })

                s.quiz_result = results
                s.submitted = True

                st.rerun()

        if s.submitted:

            st.subheader("📊 Assessment Result")

            correct = sum(
                r["passed"] for r in s.quiz_result
            )

            a, b, c = st.columns(3)

            a.metric("Score", f"{s.score}%")
            b.metric("Correct Answers", correct)
            c.metric("XP Earned", correct * 10)

            st.progress(s.score / 100)

            if s.score >= 80:

                st.success("Proficiency Level: Advanced")

            elif s.score >= 50:

                st.warning("Proficiency Level: Intermediate")

            else:

                st.error("Proficiency Level: Beginner")

            chart = pd.DataFrame({
                "Result": ["Correct", "Incorrect"],
                "Questions": [
                    correct,
                    len(questions) - correct
                ]
            })

            st.bar_chart(
                chart.set_index("Result"),
                color="#7C3AED"
            )

            st.subheader("Answer Explanations")

            for i, r in enumerate(s.quiz_result):

                with st.expander(
                    f"Question {i+1}: {r['question']}"
                ):

                    if r["passed"]:
                        st.success("Correct Answer")
                    else:
                        st.error("Incorrect Answer")

                    st.write(
                        "Correct answer: " + r["answer"]
                    )

                    st.write(r["explanation"])

# ==========================================
# MODULE 2 - PERSONALIZED LEARNING
# ==========================================

elif page == "Module 2 - Personalized Learning":

    st.title("📚 Personalized Learning & Recommendation")

    weak = ", ".join(s.weak) or chapter

    st.info("Recommended Topics: " + weak)

    if st.button("Generate Personalized Study Materials"):

        with st.spinner("Gemini AI is preparing study notes..."):

            s.materials = ask_ai(f"""
            Act as an expert college teacher.

            {context}

            Latest assessment context: {s.quiz_context}
            Student score: {s.score}%
            Weak topics: {weak}

            Provide:

            1. Introduction
            2. Detailed theory
            3. Important formulas where applicable
            4. Simple worked examples
            5. Key points
            6. Important exam questions
            7. Quick revision notes
            8. Research search keywords

            Adapt content to the student's performance.
            Use simple language and clear headings.
            Do not invent research citations.
            """)

    if s.materials:

        st.markdown(s.materials)

        st.download_button(
            "Download Study Notes",
            s.materials,
            "study_notes.md"
        )

    st.divider()

    st.subheader("🎬 Recommended Learning Resources")

    search = quote_plus(subject + " " + chapter)

    a, b, c = st.columns(3)

    a.link_button(
        "▶ YouTube Lectures",
        f"https://www.youtube.com/results?search_query={search}"
    )

    b.link_button(
        "📚 NPTEL Courses",
        "https://nptel.ac.in/courses"
    )

    c.link_button(
        "📄 IEEE Research Papers",
        f"https://ieeexplore.ieee.org/search/searchresult.jsp?queryText={search}"
    )

    st.caption(
        "Links open educational searches and course catalogs."
    )

# ==========================================
# MODULE 3 - GAMIFIED QUIZ
# ==========================================

elif page == "Module 3 - Game Arena":

    st.title("🎮 Gamified Quiz & Practice Module")

    a, b, c = st.columns(3)

    a.metric("Total XP", s.xp)
    b.metric("Level", 1 + s.xp // 100)

    if s.xp >= 500:
        badge = "Expert"
    elif s.xp >= 100:
        badge = "Achiever"
    else:
        badge = "Beginner"

    c.metric("Achievement Badge", badge)

    game = st.selectbox(
        "Select Game",
        [
            "Quiz Battle",
            "Coding Challenge",
            "Concept Map",
            "Daily Challenge"
        ]
    )

    # QUIZ BATTLE

    if game == "Quiz Battle":

        st.subheader("⚔️ AI Concept Battle")

        if st.button("Start Battle"):

            difficulty = (
                "Hard" if s.score >= 80
                else "Medium" if s.score >= 50
                else "Easy"
            )

            with st.spinner("Generating battle questions..."):

                s.battle = generate_quiz(
                    5, difficulty
                )

                s.battle_id += 1
                s.battle_start = time.time()
                s.battle_result = ""

        if s.battle:

            @st.fragment(run_every=1)
            def countdown():

                remaining = max(
                    0,
                    120 - int(
                        time.time() - s.battle_start
                    )
                )

                st.metric(
                    "Time Remaining",
                    f"{remaining}s"
                )

                st.progress(remaining / 120)

                if remaining == 0:
                    st.error("Time is up!")

            countdown()

            with st.form("battle_form"):

                answers = []

                for i, q in enumerate(s.battle):

                    answer = st.radio(
                        q["question"],
                        range(4),
                        format_func=lambda x, opts=q["options"]: opts[x],
                        index=None,
                        key=f"battle_{s.battle_id}_{i}"
                    )

                    answers.append(answer)

                finish = st.form_submit_button(
                    "Finish Battle"
                )

            if finish:

                if time.time() - s.battle_start >= 120:

                    s.battle_result = "Time expired."
                    s.battle = []
                    st.rerun()

                elif None in answers:

                    st.warning("Answer every question.")

                else:

                    points = sum(
                        answers[i] == q["answer"]
                        for i, q in enumerate(s.battle)
                    ) * 20

                    s.xp += points

                    s.battle_result = (
                        f"Battle Completed! +{points} XP"
                    )

                    s.battle = []
                    st.rerun()

        if s.battle_result:

            if s.battle_result == "Time expired.":
                st.error(s.battle_result)
            else:
                st.success(s.battle_result)

    # CODING CHALLENGE

    elif game == "Coding Challenge":

        st.subheader("💻 AI Coding Challenge")

        if st.button("Generate Coding Challenge"):

            s.code_feedback = ""

            s.challenge = ask_ai(f"""
            {context}

            Generate a beginner-friendly Python
            debugging challenge.

            Include:
            - Problem statement
            - Buggy code
            - Sample input
            - Expected output
            - Hint

            Do not reveal the solution.
            """)

        if s.challenge:

            st.markdown(s.challenge)

        code = st.text_area(
            "Enter Your Corrected Code",
            height=250
        )

        if st.button("Check Solution"):

            if code and s.challenge:

                s.code_feedback = ask_ai(f"""
                Review the student's programming solution.

                Challenge:
                {s.challenge}

                Student Code:
                {code}

                Explain correctness, errors,
                logic, edge cases and improvements.

                Clearly state that this is AI review,
                not actual code execution.
                """)

            else:

                st.warning(
                    "Generate a challenge and enter code."
                )

        if s.code_feedback:
            st.markdown(s.code_feedback)

    # CONCEPT MAP

    elif game == "Concept Map":

        st.subheader("🧠 AI Concept Map")

        if st.button("Generate Concept Map"):

            s.concept_map = ask_ai(f"""
            {context}

            Create a hierarchical concept map
            in a readable Markdown tree structure.

            Show main topic, subtopics,
            relationships and applications.
            """)

        if s.concept_map:
            st.markdown(s.concept_map)

    # DAILY CHALLENGE

    else:

        st.subheader("🔥 Daily Challenge")

        if st.button("Generate Today's Challenge"):

            s.daily_challenge = ask_ai(f"""
            {context}

            Date: {date.today()}

            Generate three practice exercises
            with hints and learning objectives.

            Adapt difficulty to score: {s.score}%.
            """)

        if s.daily_challenge:
            st.markdown(s.daily_challenge)

# ==========================================
# MODULE 4 - ATTENTION AND SCHEDULING
# ==========================================

elif page == "Module 4 - Attention and Scheduling":

    st.title("⏰ Attention & Scheduling Module")

    tab1, tab2, tab3 = st.tabs([
        "Focus Monitor",
        "AI Study Schedule",
        "Performance Report"
    ])

    # FOCUS MONITOR

    with tab1:

        st.subheader("📷 Webcam Presence Monitor")

        st.caption(
            "Face detection uses webcam snapshots. "
            "It does not measure actual concentration."
        )

        enable = st.checkbox("Enable Camera")

        if enable:

            photo = st.camera_input(
                "Capture Webcam Image"
            )

            if photo:

                image = cv2.imdecode(
                    np.frombuffer(
                        photo.getvalue(),
                        dtype=np.uint8
                    ),
                    cv2.IMREAD_COLOR
                )

                if image is not None:

                    gray = cv2.cvtColor(
                        image,
                        cv2.COLOR_BGR2GRAY
                    )

                    detector = cv2.CascadeClassifier(
                        cv2.data.haarcascades +
                        "haarcascade_frontalface_default.xml"
                    )

                    faces = detector.detectMultiScale(
                        gray,
                        scaleFactor=1.1,
                        minNeighbors=5,
                        minSize=(60, 60)
                    )

                    for x, y, w, h in faces:

                        cv2.rectangle(
                            image,
                            (x, y),
                            (x+w, y+h),
                            (0, 255, 0),
                            3
                        )

                    st.image(
                        image,
                        channels="BGR"
                    )

                    if len(faces) > 0:

                        st.success(
                            "Face Detected - Student Present"
                        )

                    else:

                        st.warning("Face Not Detected")

                else:
                    st.error("Unable to read camera image.")

        st.divider()

        st.subheader("⏱️ Study Timer")

        a, b = st.columns(2)

        if a.button("Start Study Session"):

            if s.start_time is None:
                s.start_time = time.time()

        if b.button("Stop Study Session"):

            if s.start_time is not None:

                elapsed = time.time() - s.start_time

                s.study_time += round(
                    elapsed / 60, 2
                )

                s.start_time = None

                st.success("Study Session Recorded")

        @st.fragment(run_every=1)
        def study_clock():

            if s.start_time is not None:

                elapsed = int(
                    time.time() - s.start_time
                )

                st.metric(
                    "Current Study Duration",
                    f"{elapsed//60:02d}:{elapsed%60:02d}"
                )

                if elapsed >= 1500:

                    st.warning(
                        "Take a short study break."
                    )

        study_clock()

        st.metric(
            "Total Study Time",
            f"{s.study_time:.2f} minutes"
        )

    # STUDY SCHEDULE

    with tab2:

        st.subheader("📅 Personalized AI Study Planner")

        exam = st.date_input(
            "Upcoming Exam Date",
            min_value=date.today()
        )

        hours = st.slider(
            "Daily Study Hours",
            1, 10, 3
        )

        if st.button("Generate AI Study Schedule"):

            with st.spinner("Preparing your study schedule..."):

                s.schedule = ask_ai(f"""
                Create a personalized study schedule.

                {context}

                Today: {date.today()}
                Exam Date: {exam}
                Daily Study Hours: {hours}
                Student Score: {s.score}%
                Weak Topics: {s.weak}

                Include day-wise timetable,
                important concepts, revision,
                practice tests and healthy breaks.

                Prioritize weak topics.
                Present the schedule as a table.
                """)

        if s.schedule:

            st.markdown(s.schedule)

            st.download_button(
                "Download Study Schedule",
                s.schedule,
                "study_schedule.md"
            )

        st.subheader("✅ Daily Revision Tasks")

        topics = s.weak or [chapter]

        completed = 0

        for i, topic in enumerate(topics):

            if st.checkbox(
                "Revise " + topic,
                key=f"revision_{i}_{topic}"
            ):

                completed += 1

        st.progress(
            completed / len(topics)
        )

        st.write(
            f"Completed: {completed}/{len(topics)} tasks"
        )

    # PERFORMANCE REPORT

    with tab3:

        st.subheader("📊 Exam Readiness Report")

        a, b, c = st.columns(3)

        a.metric("Latest Score", f"{s.score}%")
        b.metric("Assessments", s.quizzes)
        c.metric("XP Points", s.xp)

        if s.history:

            df = pd.DataFrame(s.history)

            st.bar_chart(
                df.set_index("Attempt")["Score"],
                color="#7C3AED"
            )

            st.dataframe(
                df,
                use_container_width=True
            )

        if st.button("Generate AI Performance Report"):

            s.report = ask_ai(f"""
            Analyze the student's actual performance.

            {context}

            Latest Score: {s.score}%
            Quizzes Completed: {s.quizzes}
            Study Minutes: {s.study_time}
            Weak Topics: {s.weak}
            Strong Topics: {s.strong}
            Assessment History: {s.history}

            Provide:

            1. Performance Analysis
            2. Strengths
            3. Weaknesses
            4. Estimated Exam Readiness
            5. Improvement Suggestions
            6. Final Conclusion

            Do not invent performance measurements.
            """)

        if s.report:

            st.markdown(s.report)

            st.download_button(
                "Download AI Report",
                s.report,
                "AI_Performance_Report.md"
            )

st.divider()

st.caption(
    "StudyAI | Advanced Learning Management System "
    "| Powered by Google Gemini AI"
)
