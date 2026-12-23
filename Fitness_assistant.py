import streamlit as st
import os
from groq import Groq
from dotenv import load_dotenv

# Load API key
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

# Page setup
st.set_page_config(
    page_title="AI Fitness Assistant",
    page_icon="💪",
    layout="wide"
)

st.title("💪 AI-Powered Fitness Assistant")
st.write("Your personal AI fitness and wellness companion!")

if not api_key:
    st.error("Groq API key not found. Please check your .env file.")
    st.stop()

client = Groq(api_key=api_key)

# -------------------------------
# SIDEBAR: USER PROFILE
# -------------------------------

st.sidebar.header("👤 Your Fitness Profile")

name = st.sidebar.text_input("Your name", "User")

age = st.sidebar.number_input(
    "Age", min_value=10, max_value=100, value=22
)

weight = st.sidebar.number_input(
    "Weight (kg)", min_value=20.0,
    max_value=300.0, value=65.0, step=0.5
)

height = st.sidebar.number_input(
    "Height (cm)", min_value=100.0,
    max_value=230.0, value=170.0, step=0.5
)

sex = st.sidebar.selectbox(
    "Calculation setting",
    ["Female", "Male"]
)

fitness_level = st.sidebar.selectbox(
    "Fitness level",
    ["Beginner", "Intermediate", "Advanced"]
)

goal = st.sidebar.selectbox(
    "Fitness goal",
    [
        "Weight loss",
        "Muscle gain",
        "Maintain weight",
        "Improve stamina",
        "General fitness"
    ]
)

activity = st.sidebar.selectbox(
    "Daily activity level",
    [
        "Sedentary",
        "Lightly active",
        "Moderately active",
        "Very active"
    ]
)

activity_factors = {
    "Sedentary": 1.2,
    "Lightly active": 1.375,
    "Moderately active": 1.55,
    "Very active": 1.725
}

# -------------------------------
# BMI CALCULATOR
# -------------------------------

st.sidebar.divider()
st.sidebar.header("📊 BMI Calculator")

bmi = weight / ((height / 100) ** 2)

st.sidebar.metric("Your BMI", f"{bmi:.1f}")

if age < 18:
    st.sidebar.info(
        "Adult BMI categories are not appropriate for people under 18."
    )
elif bmi < 18.5:
    st.sidebar.info("BMI category: Underweight")
elif bmi < 25:
    st.sidebar.success("BMI category: Normal range")
elif bmi < 30:
    st.sidebar.warning("BMI category: Overweight")
else:
    st.sidebar.warning("BMI category: Obesity range")

st.sidebar.caption(
    "BMI is a screening measure, not a diagnosis."
)

# -------------------------------
# DAILY CALORIE ESTIMATE
# -------------------------------

st.sidebar.divider()
st.sidebar.header("🔥 Daily Energy Estimate")

if age >= 18:
    # Mifflin-St Jeor equation
    if sex == "Male":
        bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
    else:
        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161

    maintenance = bmr * activity_factors[activity]

    st.sidebar.metric(
        "Estimated maintenance calories",
        f"{maintenance:.0f} kcal/day"
    )

    st.sidebar.caption(
        "Rough estimate only. Actual energy needs vary."
    )
else:
    maintenance = None
    st.sidebar.info(
        "Calorie estimates are not provided for users under 18."
    )

# -------------------------------
# PERSONALIZED PROFILE
# -------------------------------

profile = f"""
User name: {name}
Age: {age}
Weight: {weight} kg
Height: {height} cm
BMI: {bmi:.1f}
Fitness level: {fitness_level}
Fitness goal: {goal}
Daily activity: {activity}
"""

if maintenance is not None:
    profile += f"""
Estimated maintenance energy: {maintenance:.0f} kcal/day
"""

# -------------------------------
# AI SYSTEM INSTRUCTIONS
# -------------------------------

SYSTEM_PROMPT = """
You are a friendly AI-powered Fitness Assistant.

Use the user's profile to personalize your answers.

Your responsibilities:

1. Create personalized workout routines.
2. Suggest beginner-friendly exercises.
3. Give healthy and balanced meal suggestions.
4. Explain exercises and their benefits.
5. Provide general fitness and wellness guidance.
6. Suggest realistic ways to improve stamina.
7. Explain BMI and estimated energy needs carefully.

Safety rules:

- Never recommend crash diets or extreme calorie restriction.
- Do not promise rapid weight loss.
- Do not diagnose diseases or prescribe treatments.
- Do not recommend supplements or medicines as necessary.
- Encourage balanced nutrition, hydration, sleep and recovery.
- Adapt exercise suggestions to the user's fitness level.
- Recommend professional advice for injuries or medical conditions.
- BMI is only a screening measure, not a diagnosis.
- Calorie estimates are approximate, not exact prescriptions.
- For users under 18, avoid weight-loss calorie targets and
  recommend guidance from a qualified healthcare professional.
- Keep answers friendly, clear and practical.

When creating workout plans, organize them by day.
When giving meal suggestions, include balanced food options.
"""

# -------------------------------
# CHAT HISTORY
# -------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# Main page sections
tab1, tab2, tab3 = st.tabs(
    ["💬 AI Chat", "🏋️ Workout Guide", "🥗 Diet Guide"]
)

with tab1:
    st.subheader("Ask Your Fitness Assistant")

    st.write(
        f"Welcome, {name}! Let's work towards your fitness goal: {goal}."
    )

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_input = st.chat_input(
        "Ask about workouts, food or fitness..."
    )

    if user_input:
        st.session_state.messages.append(
            {"role": "user", "content": user_input}
        )

        with st.chat_message("user"):
            st.markdown(user_input)

        try:
            with st.chat_message("assistant"):
                with st.spinner("Preparing your personalized advice..."):

                    response = client.chat.completions.create(
                        model="openai/gpt-oss-20b",
                        messages=[
                            {
                                "role": "system",
                                "content": SYSTEM_PROMPT + "\n\nUSER PROFILE:\n" + profile
                            },
                            *st.session_state.messages
                        ],
                        temperature=0.7,
                        max_tokens=1000
                    )

                    answer = response.choices[0].message.content
                    st.markdown(answer)

            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )

        except Exception as e:
            st.error(f"Error: {e}")

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

with tab2:
    st.subheader("🏋️ Personalized Workout Guide")

    st.write("Generate an exercise routine based on your profile.")

    if st.button("Generate My Workout Plan"):
        try:
            with st.spinner("Creating your workout plan..."):

                result = client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {
                            "role": "system",
                            "content": SYSTEM_PROMPT
                        },
                        {
                            "role": "user",
                            "content": (
                                "Create a practical 7-day workout plan "
                                "using this profile:\n" + profile
                            )
                        }
                    ],
                    max_tokens=1200
                )

                st.markdown(
                    result.choices[0].message.content
                )

        except Exception as e:
            st.error(f"Error: {e}")

with tab3:
    st.subheader("🥗 Healthy Diet Guide")

    st.write("Get balanced meal suggestions for your fitness goal.")

    if st.button("Generate My Meal Suggestions"):
        try:
            with st.spinner("Preparing healthy meal suggestions..."):

                result = client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {
                            "role": "system",
                            "content": SYSTEM_PROMPT
                        },
                        {
                            "role": "user",
                            "content": (
                                "Suggest a balanced 7-day meal plan "
                                "based on this profile:\n" + profile
                            )
                        }
                    ],
                    max_tokens=1200
                )

                st.markdown(
                    result.choices[0].message.content
                )

        except Exception as e:
            st.error(f"Error: {e}")

# -------------------------------
# FOOTER
# -------------------------------

st.divider()
st.caption("💪 AI Fitness Assistant | Team D")
st.caption(
    "For general fitness education only. "
    "Not a substitute for professional medical advice."
)