import streamlit as st
import streamlit.components.v1 as components
from google import genai

st.set_page_config(page_title="NutriBot AI", page_icon="🥗", layout="wide")

# Read Gemini API key from Streamlit Secrets (or fallback to sidebar input for local testing)
api_key = st.secrets.get("GEMINI_API_KEY", "")

with st.sidebar:
    st.title("🥗 NutriBot Controls")
    if not api_key:
        api_key = st.text_input("Gemini API Key (local test)", type="password")
    goal = st.selectbox("Goal", ["Balanced Maintenance", "Weight Loss", "Muscle Gain"])
    diet_pref = st.selectbox("Diet Type", ["Vegetarian", "Eggetarian", "Non-Veg", "Vegan"])
    age = st.number_input("Age", min_value=10, max_value=100, value=17)
    weight = st.number_input("Weight (kg)", min_value=25.0, max_value=200.0, value=60.0)
    height = st.number_input("Height (cm)", min_value=100.0, max_value=230.0, value=170.0)

    bmi = weight / ((height / 100) ** 2)
    st.metric("BMI", f"{bmi:.1f}")

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "text": "Hi! Ask me about balanced diets, macros, or Indian meal plans."}
    ]

# Embed HTML UI header card
components.html(
    f"""
    <div style="font-family:system-ui,sans-serif;background:linear-gradient(135deg,#ecfdf5,#d1fae5);
                border:1px solid #a7f3d0;border-radius:14px;padding:16px 20px;color:#064e3b;">
        <div style="font-size:20px;font-weight:700;">NutriBot — Class 12 AI Diet Assistant</div>
        <div style="font-size:13px;margin-top:4px;">
            Profile: <b>{age}y</b> • <b>{weight}kg</b> • <b>{height}cm</b> • BMI <b>{bmi:.1f}</b> • Goal: <b>{goal}</b> ({diet_pref})
        </div>
    </div>
    """,
    height=92,
)

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["text"])

prompt = st.chat_input("Ask for a diet plan, protein sources, or nutrition advice...")
if prompt:
    st.session_state.messages.append({"role": "user", "text": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    if not api_key:
        reply = "Missing `GEMINI_API_KEY`. Add it in Streamlit Cloud → App settings → Secrets."
    else:
        client = genai.Client(api_key=api_key)
        system_instruction = (
            f"You are NutriBot, a helpful balanced-diet assistant for a Class 12 AI project. "
            f"User profile: age={age}, weight={weight}kg, height={height}cm, BMI={bmi:.1f}, "
            f"goal={goal}, diet={diet_pref}. Give practical, safe nutrition guidance with Indian options."
        )
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config={"system_instruction": system_instruction},
        )
        reply = response.text or "No response generated."

    st.session_state.messages.append({"role": "assistant", "text": reply})
    with st.chat_message("assistant"):
        st.markdown(reply)
