
import streamlit as st
from google import genai
from google.genai import types
import requests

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
    st.info("🧑‍🌾  Farmer Support\n\nSmart agricultural guidance")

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


# =====================================
# WEATHER RISK INTELLIGENCE
# =====================================

st.divider()

st.header("🌦️ Weather Risk Intelligence")

st.write(
    "Check local weather conditions and understand "
    "possible weather-related risks to your crops."
)

city = st.text_input(
    "Enter your village or city name",
    placeholder="Example: Delhi, Lucknow, Kanpur"
)

if st.button("Check Weather", type="primary"):

    if not city.strip():
        st.warning("Please enter your city or village name.")

    else:
        try:
            with st.spinner("Fetching live weather data..."):

                # Step 1: Find city coordinates
                geo_url = "https://geocoding-api.open-meteo.com/v1/search"

                geo_response = requests.get(
                    geo_url,
                    params={
                        "name": city,
                        "count": 1,
                        "language": "en",
                        "format": "json"
                    },
                    timeout=15
                )

                geo_response.raise_for_status()
                geo_data = geo_response.json()

                if not geo_data.get("results"):
                    st.error("Location not found. Please try another city.")
                    st.stop()

                location = geo_data["results"][0]

                latitude = location["latitude"]
                longitude = location["longitude"]

                # Step 2: Fetch current weather
                weather_url = "https://api.open-meteo.com/v1/forecast"

                weather_response = requests.get(
                    weather_url,
                    params={
                        "latitude": latitude,
                        "longitude": longitude,
                        "current": (
                            "temperature_2m,"
                            "relative_humidity_2m,"
                            "precipitation,"
                            "rain,"
                            "wind_speed_10m"
                        ),
                        "daily": "precipitation_sum",
                        "forecast_days": 1,
                        "timezone": "auto"
                    },
                    timeout=15
                )

                weather_response.raise_for_status()
                weather_data = weather_response.json()

                current = weather_data["current"]

                temperature = current["temperature_2m"]
                humidity = current["relative_humidity_2m"]
                rainfall = current["precipitation"]
                wind = current["wind_speed_10m"]

                # Step 3: Display weather
                st.success(
                    f"Weather data found for {location['name']}, "
                    f"{location.get('country', '')}"
                )

                col1, col2, col3, col4 = st.columns(4)

                col1.metric("Temperature", f"{temperature} °C")
                col2.metric("Humidity", f"{humidity} %")
                col3.metric("Precipitation", f"{rainfall} mm")
                col4.metric("Wind Speed", f"{wind} km/h")

                # Step 4: Basic weather risk indicators
                st.subheader("🌱 Crop Weather Risk Assessment")

                risks = []

                if temperature >= 35:
                    risks.append(
                        "High temperature: Heat stress may affect crops."
                    )

                if humidity >= 85 and 18 <= temperature <= 30:
                    risks.append(
                        "High humidity: Conditions may favour some fungal diseases."
                    )

                if rainfall >= 10:
                    risks.append(
                        "Heavy precipitation: Check for waterlogging and drainage."
                    )

                if temperature <= 5:
                    risks.append(
                        "Low temperature: Check for possible cold or frost stress."
                    )

                if risks:
                    for risk in risks:
                        st.warning(risk)
                else:
                    st.success(
                        "No major weather warning detected by these basic rules."
                    )

                st.info(
                    "These are general weather indicators, not confirmed "
                    "crop disease predictions. Actual risk depends on crop, "
                    "growth stage, soil and local field conditions."
                )

        except requests.RequestException as e:
            st.error(f"Weather API connection failed: {e}")

        except (KeyError, ValueError) as e:
            st.error(f"Could not process weather data: {e}")

st.caption(
    "FasalRakshak AI | Technology for Better Farming 🇮🇳"
)
