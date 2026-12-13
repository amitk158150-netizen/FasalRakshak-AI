
import streamlit as st
import requests
from google import genai
from google.genai import types

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="FasalRakshak AI",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM UI DESIGN
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #f5f8f3;
}

[data-testid="stSidebar"] {
    background: #123d2b;
}


/* Sidebar background */
[data-testid="stSidebar"] {
    background: #123d2b !important;
}

/* Sidebar headings and labels */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    color: #ffffff !important;
}

/* Dropdown and text input backgrounds */
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-baseweb="select"] input {
    background-color: #ffffff !important;
    color: #173b2a !important;
    -webkit-text-fill-color: #173b2a !important;
}

/* Selected dropdown text */
[data-testid="stSidebar"] [data-baseweb="select"] * {
    color: #173b2a !important;
}

/* Input placeholder */
[data-testid="stSidebar"] input::placeholder {
    color: #718078 !important;
    -webkit-text-fill-color: #718078 !important;
}

/* Sidebar buttons */
[data-testid="stSidebar"] button {
    background: #ffffff !important;
    color: #14532d !important;
}

/* Main dashboard cards */
.metric-card {
    background: #ffffff !important;
    color: #14532d !important;
}

.metric-label {
    color: #64748b !important;
}

.metric-value {
    color: #14532d !important;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #14532d;
    letter-spacing: -1px;
}

.subtitle {
    color: #64796b;
    font-size: 15px;
}

.hero {
    background: linear-gradient(120deg, #14532d, #26834b);
    padding: 30px;
    border-radius: 18px;
    color: white;
    margin: 15px 0 25px 0;
}

.hero h2 {
    color: white;
    font-size: 27px;
    margin-bottom: 8px;
}

.hero p {
    color: #e2f5e7;
    font-size: 15px;
}

.metric-card {
    background: white;
    padding: 19px;
    border-radius: 14px;
    border: 1px solid #e3ebe2;
    box-shadow: 0 3px 12px rgba(0,0,0,0.035);
    min-height: 105px;
}

.metric-label {
    color: #718078;
    font-size: 13px;
}

.metric-value {
    color: #14532d;
    font-size: 25px;
    font-weight: 800;
    margin-top: 8px;
}

.section-heading {
    color: #174c30;
    font-weight: 800;
    font-size: 23px;
    margin-top: 12px;
}

div.stButton > button {
    background: #176b3a;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
    font-weight: 600;
    transition: 0.2s;
}

div.stButton > button:hover {
    background: #104d29;
    color: white;
    border: none;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
}

.stTabs [data-baseweb="tab"] {
    background: white;
    border-radius: 8px;
    padding: 12px 18px;
}

div[data-testid="stFileUploader"] {
    background: white;
    border: 1px dashed #9ab89e;
    border-radius: 12px;
    padding: 15px;
}

.footer {
    text-align: center;
    color: #819087;
    padding: 25px;
    font-size: 12px;
}

/* Sidebar status messages */
[data-testid="stSidebar"] [data-testid="stAlert"] {
    background-color: #dcfce7 !important;
    border: 1px solid #86efac !important;
}

[data-testid="stSidebar"] [data-testid="stAlert"] p,
[data-testid="stSidebar"] [data-testid="stAlert"] span,
[data-testid="stSidebar"] [data-testid="stAlert"] div {
    color: #14532d !important;
    -webkit-text-fill-color: #14532d !important;
}

/* Sidebar bottom version text */
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #d1fae5 !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# GEMINI CONNECTION
# ==========================================

@st.cache_resource
def get_gemini_client():
    key = st.secrets.get("GEMINI_API_KEY", "").strip()

    if not key:
        return None

    return genai.Client(api_key=key)


try:
    client = get_gemini_client()
except Exception as e:
    client = None
    st.error(f"Gemini connection error: {type(e).__name__}: {e}")


# ==========================================
# SESSION STATE
# ==========================================

if "weather_data" not in st.session_state:
    st.session_state.weather_data = None

if "analysis_report" not in st.session_state:
    st.session_state.analysis_report = None


# ==========================================
# WEATHER FUNCTION
# ==========================================

def get_weather(city):

    geo_url = "https://geocoding-api.open-meteo.com/v1/search"

    geo_response = requests.get(
        geo_url,
        params={
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json"
        },
        timeout=20
    )

    geo_response.raise_for_status()

    geo_data = geo_response.json()

    if not geo_data.get("results"):
        return None

    location = geo_data["results"][0]

    weather_url = "https://api.open-meteo.com/v1/forecast"

    weather_response = requests.get(
        weather_url,
        params={
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current": (
                "temperature_2m,"
                "relative_humidity_2m,"
                "precipitation,"
                "wind_speed_10m"
            ),
            "daily": "precipitation_sum",
            "forecast_days": 1,
            "timezone": "auto"
        },
        timeout=20
    )

    weather_response.raise_for_status()

    data = weather_response.json()

    return {
        "location": location["name"],
        "country": location.get("country", ""),
        "temperature": data["current"]["temperature_2m"],
        "humidity": data["current"]["relative_humidity_2m"],
        "rain": data["current"]["precipitation"],
        "wind": data["current"]["wind_speed_10m"]
    }


# ==========================================
# CROP RISK FUNCTION
# ==========================================

def crop_risk(crop, temperature, humidity, rain, wind):

    # Initial prototype thresholds, not validated
    # agronomic recommendations.

    heat_limits = {
        "Wheat": 30,
        "Rice": 35,
        "Potato": 30,
        "Tomato": 32,
        "Maize": 35
    }

    risks = []
    actions = []

    if temperature >= heat_limits[crop]:
        risks.append("High temperature")
        actions.append(
            "Monitor heat stress and maintain suitable soil moisture."
        )

    if humidity >= 85 and 18 <= temperature <= 30:
        risks.append("High humidity")
        actions.append(
            "Inspect leaves regularly for fungal symptoms."
        )

    if rain >= 10:
        risks.append("Heavy precipitation")
        actions.append(
            "Inspect drainage and check for waterlogging."
        )

    if wind >= 30:
        risks.append("Strong wind")
        actions.append(
            "Inspect the field for lodging and physical crop damage."
        )

    if len(risks) >= 2:
        level = "High"
    elif len(risks) == 1:
        level = "Moderate"
    else:
        level = "Low"

    return level, risks, actions


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("# 🌾 FasalRakshak")
    st.caption("SMART FARMING PLATFORM")

    st.divider()

    st.markdown("### 🌱 Farm Settings")

    selected_crop = st.selectbox(
        "Select Your Crop",
        ["Wheat", "Rice", "Potato", "Tomato", "Maize"],
        key="selected_crop"
    )

    language = st.selectbox(
        "Language / भाषा",
        ["Hindi", "English"]
    )

    city = st.text_input(
        "Village / City",
        placeholder="Example: Delhi"
    )

    st.divider()

    st.markdown("### 📌 Platform")
    st.caption("AI Crop Doctor")
    st.caption("Weather Intelligence")
    st.caption("Farmer Assistance")

    st.divider()

    if client:
        st.success("Gemini AI Connected")
    else:
        st.warning("Gemini API Not Connected")

    st.caption("FasalRakshak AI | Version 2.0")


# ==========================================
# MAIN HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🌾 FasalRakshak AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Intelligent Crop Health Monitoring & Climate-Aware Farmer Assistance</div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="hero">
    <h2>Namaste, Farmer! 👨‍🌾</h2>
    <p>
    Protect your crops with AI-powered disease analysis,
    weather intelligence and smart farming guidance.
    </p>
    <b>One platform. Smarter farming. Better decisions.</b>
</div>
""", unsafe_allow_html=True)


# ==========================================
# DASHBOARD METRICS
# ==========================================

m1, m2, m3 = st.columns(3)

with m1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">SELECTED CROP</div>
        <div class="metric-value">🌱 {selected_crop}</div>
    </div>
    """, unsafe_allow_html=True)

with m2:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-label">AI ENGINE</div>
        <div class="metric-value">🤖 Gemini AI</div>
    </div>
    """, unsafe_allow_html=True)

with m3:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-label">SUPPORTED LANGUAGES</div>
        <div class="metric-value">🇮🇳 हिंदी + EN</div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# MAIN TABS
# ==========================================

tab1, tab2, tab3, tab4 = st.tabs([
    "🔬 AI Crop Doctor",
    "🌦️ Weather Intelligence",
    "🛡️ Treatment Advisor",
    "📊 Farm Insights"
])


# ==========================================
# TAB 1: AI CROP DOCTOR
# ==========================================

with tab1:

    st.markdown(
        '<div class="section-heading">🔬 AI Crop Health Scanner</div>',
        unsafe_allow_html=True
    )

    st.write(
        f"Upload a clear image of your **{selected_crop}** crop "
        "to receive a preliminary AI health assessment."
    )

    uploaded_image = st.file_uploader(
        "Upload crop or leaf image",
        type=["jpg", "jpeg", "png"],
        key="crop_image"
    )

    if uploaded_image:

        st.image(
            uploaded_image,
            caption=f"Uploaded {selected_crop} Image",
            width=450
        )

        if st.button("✨ Analyze Crop with AI", key="analyze"):

            if not client:
                st.error(
                    "Gemini API key is unavailable. "
                    "Check .streamlit/secrets.toml."
                )

            else:

                if language == "Hindi":
                    output_language = "Hindi"
                else:
                    output_language = "English"

                prompt = f"""
You are an agricultural crop health assistant.

The farmer selected: {selected_crop}.

Analyze the uploaded image carefully.
Respond in {output_language}.

Use these sections:

1. Crop identification and image quality.
2. Visible symptoms.
3. Possible disease, pest or nutrient issue.
4. Confidence level: Low, Medium or High.
5. Recommended next steps.
6. Prevention and monitoring guidance.

Important safety instructions:
- Do not claim a confirmed diagnosis from one image.
- Never invent symptoms that are not visible.
- If the selected crop does not match the image,
  clearly mention the mismatch.
- If the image is unclear, ask for another photo.
- Do not provide unsupported chemical dosage.
- Ask the farmer to consult a local KVK or
  agriculture officer before pesticide application.
- Clearly distinguish visual observations from assumptions.
"""

                try:

                    with st.spinner(
                        "🌿 Gemini AI is examining your crop..."
                    ):

                        image_part = types.Part.from_bytes(
                            data=uploaded_image.getvalue(),
                            mime_type=uploaded_image.type
                        )

                        response = client.models.generate_content(
                            model="gemini-3.8-flash",
                            contents=[prompt, image_part]
                        )

                    if response.text:

                        st.session_state.analysis_report = {
                            "crop": selected_crop,
                            "report": response.text
                        }

                        st.success("Crop analysis completed!")

                    else:
                        st.warning("AI did not return a report.")

                except Exception as e:

                    st.error(
                        f"Analysis failed: {type(e).__name__}: {e}"
                    )

    if st.session_state.analysis_report:

        report = st.session_state.analysis_report

        st.divider()

        st.markdown("### 📋 AI Crop Health Report")

        st.caption(
            f"Analyzed crop: {report['crop']}"
        )

        st.markdown(report["report"])

        st.info(
            "AI results are preliminary estimates, not laboratory "
            "diagnoses. Verify important treatment decisions with "
            "a qualified agricultural expert."
        )


# ==========================================
# TAB 2: WEATHER INTELLIGENCE
# ==========================================

with tab2:

    st.markdown(
        '<div class="section-heading">🌦️ Climate Risk Intelligence</div>',
        unsafe_allow_html=True
    )

    st.write(
        f"Weather assessment for your selected crop: **{selected_crop}**"
    )

    if st.button("🌍 Fetch Live Weather", key="weather"):

        if not city.strip():

            st.warning("Please enter your village or city in the sidebar.")

        else:

            try:

                with st.spinner("Fetching live weather information..."):

                    weather = get_weather(city.strip())

                    if weather:
                        st.session_state.weather_data = weather
                        st.success("Weather data updated successfully!")

                    else:
                        st.warning(
                            "Location not found. Try another city."
                        )

            except requests.RequestException as e:

                st.error(f"Weather connection failed: {e}")

            except (KeyError, ValueError) as e:

                st.error(f"Weather data processing failed: {e}")

    weather = st.session_state.weather_data

    if weather:

        st.markdown(
            f"### 📍 {weather['location']}, {weather['country']}"
        )

        w1, w2, w3, w4 = st.columns(4)

        with w1:
            st.metric(
                "Temperature",
                f"{weather['temperature']} °C"
            )

        with w2:
            st.metric(
                "Humidity",
                f"{weather['humidity']} %"
            )

        with w3:
            st.metric(
                "Rainfall",
                f"{weather['rain']} mm"
            )

        with w4:
            st.metric(
                "Wind Speed",
                f"{weather['wind']} km/h"
            )

        level, risks, actions = crop_risk(
            selected_crop,
            weather["temperature"],
            weather["humidity"],
            weather["rain"],
            weather["wind"]
        )

        st.divider()

        st.markdown("### 🌱 Crop-Specific Risk Assessment")

        if level == "High":
            st.error("🔴 HIGH WEATHER RISK")

        elif level == "Moderate":
            st.warning("🟠 MODERATE WEATHER RISK")

        else:
            st.success("🟢 LOW WEATHER RISK")

        if risks:

            st.markdown("**Detected indicators**")

            for risk in risks:
                st.write("⚠️", risk)

            st.markdown("**Suggested precautions**")

            for action in actions:
                st.write("✅", action)

        else:

            st.info(
                "No major risk indicator detected under the "
                "current prototype rules."
            )

        st.caption(
            "These are illustrative weather indicators, not "
            "validated crop-specific disease predictions. "
            "Actual risk depends on crop variety, growth stage, "
            "local conditions and field observations."
        )

    else:

        st.info(
            "Enter your village or city in the sidebar and "
            "click Fetch Live Weather."
        )


# ==========================================
# TAB 3: TREATMENT ADVISOR
# ==========================================

with tab3:

    st.markdown(
        '<div class="section-heading">🛡️ Farmer Treatment Advisor</div>',
        unsafe_allow_html=True
    )

    st.write(
        f"General management guidance for {selected_crop}."
    )

    st.info(
        "Treatment must be based on a verified diagnosis. "
        "Do not apply pesticides based only on an AI image result."
    )

    if st.session_state.analysis_report:

        st.markdown("### Previous AI Assessment")

        st.write(
            st.session_state.analysis_report["report"]
        )

        st.markdown("### Recommended action")

        st.write(
            "1. Inspect more plants from different parts of the field."
        )

        st.write(
            "2. Record symptoms and monitor their spread."
        )

        st.write(
            "3. Consult your local KVK or agricultural extension officer."
        )

        st.write(
            "4. Use only officially recommended treatments "
            "for the confirmed problem."
        )

    else:

        st.info(
            "First analyze a crop image in the AI Crop Doctor tab "
            "to view its assessment here."
        )


# ==========================================
# TAB 4: FARM INSIGHTS
# ==========================================

with tab4:

    st.markdown(
        '<div class="section-heading">📊 Farm Insights</div>',
        unsafe_allow_html=True
    )

    st.write("Your current project activity and farm overview.")

    st.metric(
        "Current Selected Crop",
        selected_crop
    )

    st.metric(
        "AI Analysis Available",
        "Yes" if st.session_state.analysis_report else "Not yet"
    )

    st.metric(
        "Weather Data Available",
        "Yes" if st.session_state.weather_data else "Not yet"
    )

    st.info(
        "Farm history, recovery tracking and saved reports "
        "will be added in the next development milestone."
    )


# ==========================================
# FOOTER
# ==========================================

st.markdown("""
<div class="footer">
    🌾 FasalRakshak AI | Built for Smarter Agriculture<br>
    Empowering Farmers Through Artificial Intelligence
</div>
""", unsafe_allow_html=True)
