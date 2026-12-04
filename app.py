import streamlit as st
from google import genai
import pandas as pd
import json
import time
from datetime import date
from urllib.parse import quote_plus

st.set_page_config(
    page_title="StudyAI - Learn Smarter",
    page_icon="🎓",
    layout="wide"
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #f5f3ff;
    color: #172033;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#312e81,#6d28d9);
}
[data-testid="stSidebar"] * {
    color: white;
}
[data-testid="stSidebar"] input {
    color: #172033;
}
[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #ddd6fe;
    box-shadow: 0 4px 12px #ddd6fe;
}
.stButton > button {
    background: linear-gradient(90deg,#4f46e5,#9333ea);
    color: white;
    border: none;
    border-radius: 10px;
    width: 100%;
    font-weight: bold;
}
.banner {
    background: linear-gradient(90deg,#4f46e5,#9333ea);
    color: white;
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 25px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION DATA ----------------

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
    "concept_map": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------------- LOGIN ----------------

if not st.session_state.login:

    st.markdown("""
    <div class="banner">
    <h1>🎓 StudyAI - Learn Smarter</h1>
    <p>Advanced Online Learning Management System
    and Student Engagement System</p>
    </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 2, 1])

    with center:
        st.subheader("Student Login")
        name = st.text_input("Student Name")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if name and password:
                st.session_state.name = name
                st.session_state.login = True
                st.rerun()
            else:
                st.warning("Enter your name and password")

        st.caption("Demo login: enter any name and password.")

    st.stop()

# ---------------- GEMINI API ----------------

st.sidebar.title("🎓 StudyAI")
st.sidebar.write("Welcome, " + st.session_state.name)

api_key = st.secrets.get("GEMINI_API_KEY", "")

if not api_key:
    api_key = st.sidebar.text_input(
        "Gemini API Key",
        type="password"
    )

model = st.sidebar.text_input(
    "Gemini Model",
    value="gemini-2.5-flash"
)

def ask_ai(prompt):
    if not api_key:
        st.error("Please configure your Gemini API key.")
        return ""

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=model,
            contents=prompt
        )

        return response.text or ""

    except Exception as e:
        st.error("Gemini API Error: " + str(e))
        return ""

if st.sidebar.button("Test API Connection"):
    reply = ask_ai("Reply with Connection Successful")
    if reply:
        st.sidebar.success("Gemini AI Connected")

# ---------------- NAVIGATION ----------------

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

branch = st.sidebar.text_input("Branch", "CSE")
subject = st.sidebar.text_input("Subject", "Data Structures")
chapter = st.sidebar.text_input("Chapter", "Arrays")

if st.sidebar.button("Logout"):
    st.session_state.clear()
    st.rerun()

context = f"""
Field: {field}
Branch: {branch}
Subject: {subject}
Chapter: {chapter}
"""

# ---------------- QUIZ GENERATOR ----------------

def generate_quiz(count, difficulty):

    prompt = f"""
    Generate {count} multiple choice questions.

    {context}

    Difficulty: {difficulty}

    Return only a valid JSON array.
    Each question must have this format:

    {{
        "question": "Question text",
        "options": ["Option A","Option B","Option C","Option D"],
        "answer": 0,
        "topic": "Concept name",
        "explanation": "Correct answer explanation"
    }}

    The answer must be the correct option index from 0 to 3.
    Do not include markdown.
    """

    result = ask_ai(prompt)

    if not result:
        return []

    try:
        result = result.replace("```json", "")
        result = result.replace("```", "").strip()

        questions = json.loads(result)

        if not isinstance(questions, list):
            raise ValueError("Expected a list")

        for q in questions:
            if len(q["options"]) != 4:
                raise ValueError("Invalid options")
            if q["answer"] not in range(4):
                raise ValueError("Invalid answer")

        return questions

    except Exception:
        st.error("Invalid AI response. Generate again.")
        return []

# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.markdown("""
    <div class="banner">
    <h1>🚀 StudyAI Dashboard</h1>
    <p>Personalized learning. Smarter preparation.
    Better performance.</p>
    </div>
    """, unsafe_allow_html=True)

    a, b, c, d = st.columns(4)

    a.metric("Overall Mastery", f"{st.session_state.score}%")
    b.metric("Quizzes Completed", st.session_state.quizzes)
    c.metric("Study Time", f"{st.session_state.study_time} min")
    d.metric("Reward Points", f"{st.session_state.xp} XP")

    st.subheader("📊 Performance Analysis")

    if st.session_state.history:

        df = pd.DataFrame(st.session_state.history)

        st.line_chart(df.set_index("Attempt")["Score"])
        st.dataframe(df, use_container_width=True)

        st.download_button(
            "Download Performance Report",
            df.to_csv(index=False),
            "performance.csv",
            "text/csv"
        )

    else:
        st.info("Complete your first assessment to view performance.")

    left, right = st.columns(2)

    with left:
        st.subheader("⚠️ Weak Concepts")

        if st.session_state.weak:
            for topic in st.session_state.weak:
                st.error(topic)
        else:
            st.info("No weak concepts recorded.")

    with right:
        st.subheader("🏆 Strong Concepts")

        if st.session_state.strong:
            for topic in st.session_state.strong:
                st.success(topic)
        else:
            st.info("Complete a diagnostic assessment.")

    st.subheader("Exam Readiness")
    st.progress(st.session_state.score / 100)

    if st.session_state.quizzes == 0:
        st.info("Assessment required.")
    elif st.session_state.score >= 80:
        st.success("Excellent preparation")
    elif st.session_state.score >= 50:
        st.warning("Moderate preparation - revise weak topics")
    else:
        st.error("More preparation required")

# ---------------- MODULE 1 ----------------

elif page == "Module 1 - Diagnostic Assessment":

    st.title("📝 Diagnostic Assessment Module")

    st.write("Generate real-time AI questions for your chapter.")

    count = st.selectbox("Number of Questions", [5, 10, 15, 20])

    difficulty = st.selectbox(
        "Difficulty",
        ["Easy", "Medium", "Hard"]
    )

    if st.button("Generate AI Assessment"):

        with st.spinner("Gemini AI is generating questions..."):
            st.session_state.questions = generate_quiz(
                count, difficulty
            )

    questions = st.session_state.questions

    if questions:

        with st.form("assessment"):

            answers = []

            for i, q in enumerate(questions):

                st.markdown(f"**{i+1}. {q['question']}**")

                answer = st.radio(
                    "Select Answer",
                    range(len(q["options"])),
                    format_func=lambda x, opts=q["options"]: opts[x],
                    index=None,
                    key=f"question_{i}"
                )

                answers.append(answer)

            submit = st.form_submit_button("Submit Assessment")

        if submit:

            if None in answers:
                st.warning("Answer all questions.")
            else:

                correct = 0
                topic_results = {}

                for i, q in enumerate(questions):

                    topic = q["topic"]
                    passed = answers[i] == q["answer"]

                    topic_results.setdefault(topic, []).append(passed)

                    if passed:
                        correct += 1
                        st.success(f"Question {i+1}: Correct")
                    else:
                        st.error(
                            f"Question {i+1}: Correct answer is "
                            + q["options"][q["answer"]]
                        )

                    st.write(q["explanation"])

                score = round(correct / len(questions) * 100)

                st.session_state.weak = [
                    t for t, r in topic_results.items()
                    if sum(r) / len(r) < 0.7
                ]

                st.session_state.strong = [
                    t for t, r in topic_results.items()
                    if sum(r) / len(r) >= 0.7
                ]

                st.session_state.score = score
                st.session_state.quizzes += 1
                st.session_state.xp += correct * 10

                st.session_state.history.append({
                    "Attempt": st.session_state.quizzes,
                    "Subject": subject,
                    "Score": score
                })

                st.metric("Assessment Score", f"{score}%")
                st.progress(score / 100)

                if score >= 80:
                    st.success("Proficiency Level: Advanced")
                elif score >= 50:
                    st.warning("Proficiency Level: Intermediate")
                else:
                    st.error("Proficiency Level: Beginner")

                st.bar_chart(pd.DataFrame({
                    "Result": ["Correct", "Incorrect"],
                    "Questions": [
                        correct,
                        len(questions) - correct
                    ]
                }).set_index("Result"))

# ---------------- MODULE 2 ----------------

elif page == "Module 2 - Personalized Learning":

    st.title("📚 Personalized Learning and Recommendation")

    weak = ", ".join(st.session_state.weak) or chapter

    st.info("Recommended topics: " + weak)

    if st.button("Generate Personalized Study Materials"):

        with st.spinner("Gemini AI is preparing study materials..."):

            st.session_state.materials = ask_ai(f"""
            Act as an expert college teacher.

            {context}

            Student score: {st.session_state.score}%
            Weak topics: {weak}

            Provide:
            1. Simple introduction
            2. Detailed theory
            3. Important formulas where applicable
            4. Worked examples
            5. Key points
            6. Exam important questions
            7. Quick revision notes
            8. Research search keywords

            Adapt difficulty to the student's performance.
            Use clear headings and simple language.
            Do not invent research citations.
            """)

    if st.session_state.materials:

        st.markdown(st.session_state.materials)

        st.download_button(
            "Download Study Notes",
            st.session_state.materials,
            "study_notes.md"
        )

    st.subheader("🎬 Recommended Learning Resources")

    search = quote_plus(subject + " " + chapter)

    a, b, c = st.columns(3)

    a.link_button(
        "YouTube Lectures",
        f"https://www.youtube.com/results?search_query={search}"
    )

    b.link_button(
        "NPTEL Courses",
        "https://nptel.ac.in/courses"
    )

    c.link_button(
        "IEEE Research Papers",
        f"https://ieeexplore.ieee.org/search/searchresult.jsp?queryText={search}"
    )

    st.caption("Resource links open relevant searches or course catalogs.")

# ---------------- MODULE 3 ----------------

elif page == "Module 3 - Game Arena":

    st.title("🎮 Gamified Quiz and Practice Module")

    a, b = st.columns(2)

    a.metric("Total XP", st.session_state.xp)
    b.metric("Level", 1 + st.session_state.xp // 100)

    if st.session_state.xp >= 500:
        st.success("🏆 Expert Badge")
    elif st.session_state.xp >= 100:
        st.success("🥈 Achiever Badge")
    else:
        st.info("🥉 Beginner Badge")

    game = st.selectbox(
        "Select Game",
        [
            "Quiz Battle",
            "Coding Challenge",
            "Concept Map",
            "Daily Challenge"
        ]
    )

    if game == "Quiz Battle":

        st.subheader("⚔️ AI Concept Battle")

        if st.button("Start Battle"):

            difficulty = (
                "Hard" if st.session_state.score >= 80
                else "Medium" if st.session_state.score >= 50
                else "Easy"
            )

            st.session_state.battle = generate_quiz(
                5, difficulty
            )

            st.session_state.battle_start = time.time()

        questions = st.session_state.battle

        if questions:

            @st.fragment(run_every=1)
            def countdown():

                remaining = max(
                    0,
                    120 - int(
                        time.time() -
                        st.session_state.battle_start
                    )
                )

                st.metric("Time Remaining", f"{remaining}s")
                st.progress(remaining / 120)

            countdown()

            with st.form("battle_form"):

                answers = []

                for i, q in enumerate(questions):

                    answer = st.radio(
                        q["question"],
                        range(4),
                        format_func=lambda x, opts=q["options"]: opts[x],
                        index=None,
                        key=f"battle_{i}"
                    )

                    answers.append(answer)

                finish = st.form_submit_button("Finish Battle")

            if finish:

                if time.time() - st.session_state.battle_start > 120:
                    st.error("Time is up!")
                    st.session_state.battle = []

                elif None in answers:
                    st.warning("Answer every question.")

                else:

                    points = sum(
                        answers[i] == q["answer"]
                        for i, q in enumerate(questions)
                    ) * 20

                    st.session_state.xp += points
                    st.success(f"Battle Completed! +{points} XP")
                    st.session_state.battle = []

    elif game == "Coding Challenge":

        st.subheader("💻 AI Coding Challenge")

        if st.button("Generate Coding Challenge"):

            st.session_state.challenge = ask_ai(f"""
            {context}

            Generate a beginner-friendly Python debugging challenge.
            Include buggy code, problem statement,
            sample input, expected output and a hint.
            Do not reveal the solution.
            """)

        st.markdown(st.session_state.challenge)

        code = st.text_area("Enter Your Corrected Code", height=250)

        if st.button("Check Solution"):

            if code and st.session_state.challenge:

                feedback = ask_ai(f"""
                Review this programming challenge and student answer.

                Challenge:
                {st.session_state.challenge}

                Student code:
                {code}

                Check correctness, logic and edge cases.
                Explain errors and provide improvements.
                Clearly state that this is AI review,
                not actual code execution.
                """)

                st.markdown(feedback)

            else:
                st.warning("Generate a challenge and enter code.")

    elif game == "Concept Map":

        st.subheader("🧠 AI Concept Map")

        if st.button("Generate Concept Map"):

            st.session_state.concept_map = ask_ai(f"""
            {context}

            Create a hierarchical concept map using
            a clear Markdown tree structure.
            Show relationships between the main topic,
            subtopics and applications.
            """)

        st.markdown(st.session_state.concept_map)

    else:

        st.subheader("🔥 Daily Challenge")

        if st.button("Generate Today's Challenge"):

            result = ask_ai(f"""
            {context}
            Date: {date.today()}

            Create three short practice exercises
            with hints and learning objectives.
            """)

            st.markdown(result)

# ---------------- MODULE 4 ----------------

elif page == "Module 4 - Attention and Scheduling":

    st.title("⏰ Attention and Scheduling Module")

    tab1, tab2, tab3 = st.tabs([
        "Focus Monitor",
        "AI Study Schedule",
        "Performance Report"
    ])

    with tab1:

        st.subheader("📷 Webcam Presence Monitor")

        st.caption(
            "Camera snapshots are used for face detection, "
            "not measurement of actual attention."
        )

        enable = st.checkbox("Enable Camera")

        if enable:

            photo = st.camera_input("Capture Webcam Image")

            if photo:

                import cv2
                import numpy as np

                image = cv2.imdecode(
                    np.frombuffer(
                        photo.getvalue(),
                        dtype=np.uint8
                    ),
                    cv2.IMREAD_COLOR
                )

                gray = cv2.cvtColor(
                    image, cv2.COLOR_BGR2GRAY
                )

                detector = cv2.CascadeClassifier(
                    cv2.data.haarcascades +
                    "haarcascade_frontalface_default.xml"
                )

                faces = detector.detectMultiScale(
                    gray, 1.1, 5
                )

                for x, y, w, h in faces:

                    cv2.rectangle(
                        image,
                        (x, y),
                        (x+w, y+h),
                        (0, 255, 0),
                        3
                    )

                st.image(image, channels="BGR")

                if len(faces) > 0:
                    st.success("Face detected - Student present")
                else:
                    st.warning("Face not detected")

        st.subheader("Study Timer")

        a, b = st.columns(2)

        if a.button("Start Study Session"):

            if st.session_state.start_time is None:
                st.session_state.start_time = time.time()

        if b.button("Stop Study Session"):

            if st.session_state.start_time is not None:

                elapsed = (
                    time.time() -
                    st.session_state.start_time
                )

                st.session_state.study_time += round(
                    elapsed / 60, 2
                )

                st.session_state.start_time = None

                st.success("Study session recorded.")

        @st.fragment(run_every=1)
        def study_clock():

            if st.session_state.start_time is not None:

                elapsed = int(
                    time.time() -
                    st.session_state.start_time
                )

                st.metric(
                    "Current Study Duration",
                    f"{elapsed//60:02d}:{elapsed%60:02d}"
                )

                if elapsed >= 1500:
                    st.warning("Take a short study break.")

        study_clock()

        st.metric(
            "Total Study Time",
            f"{st.session_state.study_time} minutes"
        )

    with tab2:

        st.subheader("📅 Personalized AI Study Planner")

        exam = st.date_input(
            "Upcoming Exam Date",
            min_value=date.today()
        )

        hours = st.slider(
            "Daily Study Hours", 1, 10, 3
        )

        if st.button("Generate AI Study Schedule"):

            st.session_state.schedule = ask_ai(f"""
            Create a personalized daily study schedule.

            {context}

            Today's date: {date.today()}
            Exam date: {exam}
            Daily available hours: {hours}
            Assessment score: {st.session_state.score}%
            Weak topics: {st.session_state.weak}

            Include a day-wise timetable,
            weak topic priorities, revision,
            practice tests and healthy breaks.
            Present the schedule as a table.
            """)

        if st.session_state.schedule:

            st.markdown(st.session_state.schedule)

            st.download_button(
                "Download Study Schedule",
                st.session_state.schedule,
                "study_schedule.md"
            )

        st.subheader("Daily Revision Tasks")

        topics = st.session_state.weak or [chapter]

        completed = 0

        for i, topic in enumerate(topics):

            if st.checkbox(
                "Revise " + topic,
                key=f"revision_{i}_{topic}"
            ):
                completed += 1

        st.progress(completed / len(topics))

        st.write(
            f"Completed: {completed}/{len(topics)} tasks"
        )

    with tab3:

        st.subheader("📊 Exam Readiness Report")

        a, b, c = st.columns(3)

        a.metric("Mastery", f"{st.session_state.score}%")
        b.metric("Assessments", st.session_state.quizzes)
        c.metric("XP Points", st.session_state.xp)

        if st.session_state.history:

            df = pd.DataFrame(st.session_state.history)

            st.bar_chart(df.set_index("Attempt")["Score"])

            st.dataframe(df, use_container_width=True)

        if st.button("Generate AI Performance Report"):

            report = ask_ai(f"""
            Analyze this student's actual recorded performance.

            {context}

            Score: {st.session_state.score}%
            Quizzes: {st.session_state.quizzes}
            Study minutes: {st.session_state.study_time}
            Weak topics: {st.session_state.weak}
            Strong topics: {st.session_state.strong}

            Provide strengths, weaknesses,
            exam readiness, improvement suggestions
            and a final conclusion.
            Do not invent performance measurements.
            """)

            st.markdown(report)

st.divider()
st.caption("StudyAI | Powered by Google Gemini AI")
