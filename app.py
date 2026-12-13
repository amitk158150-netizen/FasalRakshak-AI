
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="FasalRakshak AI",
    page_icon="🌾",
    layout="wide"
)

# Secure API connection
client = None

try:
    api_key = st.secrets["GEMINI_API_KEY"].strip()
    client = genai.Client(api_key=api_key)

except Exception as e:
    st.error(
        f"Gemini Setup Error: {type(e).__name__}: {e}"
    )

# Website design
st.markdown("""
<style>
.stApp {
    background-color: #f4f8f1;
}
.main-title {
    color: #176b3a;
    font-size: 42px;
    font-weight: 800;
}
.subtitle {
    color: #55705c;
    font-size: 18px;
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="main-title">🌾 FasalRakshak AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">AI-Powered Crop Health & Farmer Assistance</div>',
    unsafe_allow_html=True
)

st.divider()

st.subheader("👨‍🌾 Welcome, Farmer!")
st.write(
    "Upload your crop image to check for possible diseases "
    "and get preliminary crop health guidance."
)

col1, col2, col3 = st.columns(3)

with col1:
    st.info("🌱 Crop Health\n\nAI-based crop image analysis")

with col2:
    st.info("🌦️ Climate Risk\n\nWeather risk monitoring - coming soon")

with col3:
    st.info("🧑‍🌾 Farmer Support\n\nSmart agricultural guidance")

st.divider()

st.subheader("🔍 AI Crop Doctor")

crop = st.selectbox(
    "Select your crop",
    ["Wheat", "Rice", "Potato", "Tomato", "Maize"]
)

language = st.selectbox(
    "Choose your language",
    ["English", "Hindi"]
)

uploaded_image = st.file_uploader(
    "Upload a clear photo of your crop or affected leaf",
    type=["jpg", "jpeg", "png"]
)

if uploaded_image:
    st.image(
        uploaded_image,
        caption="Uploaded Crop Image",
        width=400
    )

    if st.button("🌿 Analyze Crop with AI", type="primary"):

        if client is None:
            st.error(
                "Gemini API key not found. "
                "Please check .streamlit/secrets.toml"
            )

        else:
            prompt = f"""
            You are an agricultural crop health assistant.

            Analyze the uploaded image of the crop: {crop}.

            Respond in {language}.

            Give the following information:

            1. Observed visual symptoms.
            2. Possible disease or pest problem.
            3. Confidence level: Low, Medium or High.
            4. Recommended next steps.
            5. Prevention suggestions.

            Important:
            - Do not claim a confirmed diagnosis from an image alone.
            - If the image is unclear, ask for a better image.
            - If you cannot identify the problem, say so.
            - Do not recommend unsafe chemical dosages.
            - Suggest consulting a local agriculture expert
              before applying pesticides.
            """

            try:
                with st.spinner(
                    "AI is examining your crop image..."
                ):
                    image_part = types.Part.from_bytes(
                        data=uploaded_image.getvalue(),
                        mime_type=uploaded_image.type
                    )

                    response = client.models.generate_content(
                        model="gemini-3.8-flash",
                        contents=[prompt, image_part]
                    )

                st.success("Crop analysis completed!")

                st.subheader("🌾 AI Crop Health Report")

                if response.text:
                    st.markdown(response.text)
                else:
                    st.warning(
                        "AI did not return a text report. "
                        "Please try another image."
                    )

            except Exception as e:
                st.error(
                    "Analysis failed. Please check your API "
                    "connection and try again."
                )
                st.caption(str(e))

st.divider()

st.caption(
    "FasalRakshak AI | Technology for Better Farming 🇮🇳"
)
