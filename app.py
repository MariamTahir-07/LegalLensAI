import streamlit as st
import os
import json
import time
import base64
import tempfile
from PIL import Image
import pytesseract
import fitz  # PyMuPDF
from groq import Groq
from gtts import gTTS
import io
import re

# ─── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Legal Lens AI ⚖️",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─── LANGUAGE CONFIG ───────────────────────────────────────────────────────────
LANGUAGES = {
    "English": {"code": "en", "gtts_code": "en", "flag": "🇺🇸"},
    "اردو (Urdu)": {"code": "ur", "gtts_code": "ur", "flag": "🇵🇰"},
    "हिंदी (Hindi)": {"code": "hi", "gtts_code": "hi", "flag": "🇮🇳"},
    "العربية (Arabic)": {"code": "ar", "gtts_code": "ar", "flag": "🇸🇦"},
    "français (French)": {"code": "fr", "gtts_code": "fr", "flag": "🇫🇷"},
    "Español (Spanish)": {"code": "es", "gtts_code": "es", "flag": "🇪🇸"},
}

UI_STRINGS = {
    "English": {
        "title": "⚖️ LEGAL LENS AI",
        "subtitle": "Your Smart Legal Protector — Understand Any Document Instantly",
        "upload_label": "📄 Upload Your Document",
        "upload_help": "Upload PDF, Image (JPG/PNG) or paste text below",
        "paste_label": "📝 Or Paste Document Text Here",
        "paste_placeholder": "Paste your contract, agreement or legal text here...",
        "analyze_btn": "🔍 ANALYZE DOCUMENT",
        "sample_rent": "🏠 Rent Sample",
        "sample_job": "💼 Job Sample",
        "clear_btn": "🗑️ Clear",
        "lang_label": "🌍 Select Output Language",
        "analyzing": "🧠 AI is reading your document...",
        "ocr_step": "📖 Reading document...",
        "ai_step": "⚖️ Analyzing legal clauses...",
        "done_step": "✅ Analysis complete!",
        "fairness": "📊 Fairness Score",
        "recommendation": "🎯 Final Recommendation",
        "warnings": "🚨 Dangerous Clauses",
        "risks": "⚠️ Risks / Review Points",
        "pros": "✅ Benefits for You",
        "summary": "📋 Simple Summary",
        "voice_btn": "🔊 Play Voice Explanation",
        "voice_playing": "🔊 Playing...",
        "copy_btn": "📋 Copy Report",
        "no_doc": "⚠️ Please upload or paste a document first!",
        "high_risk": "HIGH RISK",
        "medium_risk": "MEDIUM RISK",
        "low_risk": "LOW RISK",
        "avoid": "❌ AVOID / REVIEW FIRST",
        "careful": "⚠️ BE CAREFUL",
        "safe": "✅ SAFE TO SIGN",
    },
    "اردو (Urdu)": {
        "title": "⚖️ لیگل لینس اے آئی",
        "subtitle": "آپ کا ذہین قانونی محافظ — کوئی بھی دستاویز فوری سمجھیں",
        "upload_label": "📄 اپنی دستاویز اپ لوڈ کریں",
        "upload_help": "PDF، تصویر (JPG/PNG) اپ لوڈ کریں یا نیچے متن چسپاں کریں",
        "paste_label": "📝 یا دستاویز کا متن یہاں چسپاں کریں",
        "paste_placeholder": "اپنا معاہدہ، کنٹریکٹ یا قانونی متن یہاں چسپاں کریں...",
        "analyze_btn": "🔍 دستاویز کا تجزیہ کریں",
        "sample_rent": "🏠 کرایہ نامہ نمونہ",
        "sample_job": "💼 ملازمت نمونہ",
        "clear_btn": "🗑️ صاف کریں",
        "lang_label": "🌍 آؤٹ پٹ زبان منتخب کریں",
        "analyzing": "🧠 اے آئی آپ کی دستاویز پڑھ رہا ہے...",
        "ocr_step": "📖 دستاویز پڑھی جا رہی ہے...",
        "ai_step": "⚖️ قانونی دفعات کا تجزیہ ہو رہا ہے...",
        "done_step": "✅ تجزیہ مکمل!",
        "fairness": "📊 انصاف کا اسکور",
        "recommendation": "🎯 حتمی سفارش",
        "warnings": "🚨 خطرناک دفعات",
        "risks": "⚠️ خطرات / جائزہ پوائنٹس",
        "pros": "✅ آپ کے لیے فوائد",
        "summary": "📋 آسان خلاصہ",
        "voice_btn": "🔊 آواز میں سنیں",
        "voice_playing": "🔊 چل رہا ہے...",
        "copy_btn": "📋 رپورٹ کاپی کریں",
        "no_doc": "⚠️ براہ کرم پہلے دستاویز اپ لوڈ یا چسپاں کریں!",
        "high_risk": "زیادہ خطرہ",
        "medium_risk": "درمیانہ خطرہ",
        "low_risk": "کم خطرہ",
        "avoid": "❌ گریز کریں / پہلے جائزہ لیں",
        "careful": "⚠️ محتاط رہیں",
        "safe": "✅ دستخط کے لیے محفوظ",
    },
    "हिंदी (Hindi)": {
        "title": "⚖️ लीगल लेंस AI",
        "subtitle": "आपका स्मार्ट कानूनी रक्षक — कोई भी दस्तावेज़ तुरंत समझें",
        "upload_label": "📄 अपना दस्तावेज़ अपलोड करें",
        "upload_help": "PDF, Image (JPG/PNG) अपलोड करें या नीचे टेक्स्ट पेस्ट करें",
        "paste_label": "📝 या दस्तावेज़ का टेक्स्ट यहाँ पेस्ट करें",
        "paste_placeholder": "अपना अनुबंध, समझौता या कानूनी टेक्स्ट यहाँ पेस्ट करें...",
        "analyze_btn": "🔍 दस्तावेज़ विश्लेषण करें",
        "sample_rent": "🏠 किराया नमूना",
        "sample_job": "💼 नौकरी नमूना",
        "clear_btn": "🗑️ साफ करें",
        "lang_label": "🌍 आउटपुट भाषा चुनें",
        "analyzing": "🧠 AI आपका दस्तावेज़ पढ़ रहा है...",
        "ocr_step": "📖 दस्तावेज़ पढ़ा जा रहा है...",
        "ai_step": "⚖️ कानूनी धाराओं का विश्लेषण हो रहा है...",
        "done_step": "✅ विश्लेषण पूर्ण!",
        "fairness": "📊 निष्पक्षता स्कोर",
        "recommendation": "🎯 अंतिम सिफारिश",
        "warnings": "🚨 खतरनाक धाराएं",
        "risks": "⚠️ जोखिम / समीक्षा बिंदु",
        "pros": "✅ आपके लिए लाभ",
        "summary": "📋 सरल सारांश",
        "voice_btn": "🔊 आवाज़ में सुनें",
        "voice_playing": "🔊 चल रहा है...",
        "copy_btn": "📋 रिपोर्ट कॉपी करें",
        "no_doc": "⚠️ कृपया पहले दस्तावेज़ अपलोड या पेस्ट करें!",
        "high_risk": "उच्च जोखिम",
        "medium_risk": "मध्यम जोखिम",
        "low_risk": "कम जोखिम",
        "avoid": "❌ टालें / पहले समीक्षा करें",
        "careful": "⚠️ सावधान रहें",
        "safe": "✅ हस्ताक्षर के लिए सुरक्षित",
    },
}

# Fallback for languages not fully translated
for lang in LANGUAGES:
    if lang not in UI_STRINGS:
        UI_STRINGS[lang] = UI_STRINGS["English"]

# ─── CSS ───────────────────────────────────────────────────────────────────────
def load_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700;800&family=JetBrains+Mono:wght@400;700&display=swap');

    :root {
        --bg: #0a0d14;
        --bg2: #111420;
        --bg3: #161b2e;
        --card: #1a2035;
        --border: #2a3050;
        --green: #00ff88;
        --green2: #00cc6a;
        --red: #ff3b5c;
        --yellow: #ffd600;
        --orange: #ff7a1a;
        --blue: #4facfe;
        --purple: #a855f7;
        --text: #e8eaf6;
        --muted: #8892b0;
    }

    * { box-sizing: border-box; }

    html, body, .stApp {
        background: var(--bg) !important;
        font-family: 'Sora', sans-serif;
        color: var(--text);
    }

    /* Hide Streamlit chrome */
    #MainMenu, footer, header { visibility: hidden; }
    .stDeployButton { display: none; }

    /* ── HERO HEADER ── */
    .hero {
        text-align: center;
        padding: 2.5rem 1rem 1.5rem;
        background: radial-gradient(ellipse 80% 60% at 50% -20%, rgba(0,255,136,0.12) 0%, transparent 70%);
        border-bottom: 1px solid var(--border);
        margin-bottom: 1.5rem;
    }
    .hero-title {
        font-size: clamp(2rem, 5vw, 3.5rem);
        font-weight: 800;
        letter-spacing: -1px;
        background: linear-gradient(135deg, var(--green) 0%, var(--blue) 50%, var(--purple) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0;
        line-height: 1.1;
    }
    .hero-sub {
        font-size: 1rem;
        color: var(--muted);
        margin: 0.5rem 0 0;
        font-weight: 300;
    }
    .hero-badge {
        display: inline-block;
        background: rgba(0,255,136,0.1);
        border: 1px solid rgba(0,255,136,0.3);
        color: var(--green);
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 2px;
        padding: 0.2rem 0.8rem;
        border-radius: 20px;
        text-transform: uppercase;
        margin-bottom: 0.8rem;
    }

    /* ── CARDS ── */
    .card {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: border-color 0.2s;
    }
    .card:hover { border-color: rgba(0,255,136,0.3); }
    .card-title {
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
        color: var(--green);
        margin-bottom: 1rem;
    }

    /* ── BUTTONS ── */
    .stButton > button {
        background: var(--card) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
        font-family: 'Sora', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        padding: 0.5rem 1.2rem !important;
        transition: all 0.2s !important;
    }
    .stButton > button:hover {
        border-color: var(--green) !important;
        color: var(--green) !important;
        box-shadow: 0 0 15px rgba(0,255,136,0.15) !important;
    }

    /* Analyze button special */
    div[data-testid="column"]:has(.analyze-wrap) .stButton > button,
    .analyze-btn .stButton > button {
        background: linear-gradient(135deg, var(--green2), #00a855) !important;
        color: #000 !important;
        border: none !important;
        font-size: 1rem !important;
        font-weight: 800 !important;
        padding: 0.75rem 2rem !important;
        border-radius: 12px !important;
        letter-spacing: 0.5px;
        box-shadow: 0 4px 20px rgba(0,255,136,0.3) !important;
    }

    /* ── SCORE ── */
    .score-ring {
        text-align: center;
        padding: 1rem 0;
    }
    .score-number {
        font-size: 4rem;
        font-weight: 800;
        font-family: 'JetBrains Mono', monospace;
        line-height: 1;
    }
    .score-label {
        font-size: 0.7rem;
        letter-spacing: 3px;
        text-transform: uppercase;
        color: var(--muted);
        margin-top: 0.3rem;
    }
    .risk-badge {
        display: inline-block;
        padding: 0.3rem 1rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 1px;
        margin-top: 0.5rem;
    }
    .risk-high { background: rgba(255,59,92,0.15); border: 1px solid var(--red); color: var(--red); }
    .risk-medium { background: rgba(255,214,0,0.1); border: 1px solid var(--yellow); color: var(--yellow); }
    .risk-low { background: rgba(0,255,136,0.1); border: 1px solid var(--green); color: var(--green); }

    /* ── RECOMMENDATION ── */
    .rec-avoid {
        background: linear-gradient(135deg, rgba(255,59,92,0.15), rgba(255,59,92,0.05));
        border: 2px solid var(--red);
        border-radius: 12px;
        padding: 1rem 1.5rem;
        text-align: center;
        font-size: 1.4rem;
        font-weight: 800;
        color: var(--red);
        letter-spacing: 1px;
        animation: pulse-red 2s infinite;
    }
    .rec-careful {
        background: linear-gradient(135deg, rgba(255,214,0,0.1), rgba(255,122,26,0.05));
        border: 2px solid var(--yellow);
        border-radius: 12px;
        padding: 1rem 1.5rem;
        text-align: center;
        font-size: 1.4rem;
        font-weight: 800;
        color: var(--yellow);
        letter-spacing: 1px;
    }
    .rec-safe {
        background: linear-gradient(135deg, rgba(0,255,136,0.1), rgba(0,204,106,0.05));
        border: 2px solid var(--green);
        border-radius: 12px;
        padding: 1rem 1.5rem;
        text-align: center;
        font-size: 1.4rem;
        font-weight: 800;
        color: var(--green);
        letter-spacing: 1px;
    }

    @keyframes pulse-red {
        0%,100% { box-shadow: 0 0 0 0 rgba(255,59,92,0); }
        50% { box-shadow: 0 0 20px 5px rgba(255,59,92,0.2); }
    }

    /* ── WARNING ITEMS ── */
    .warn-item {
        background: rgba(255,59,92,0.06);
        border-left: 4px solid var(--red);
        border-radius: 0 10px 10px 0;
        padding: 0.8rem 1rem;
        margin-bottom: 0.7rem;
    }
    .warn-title { font-weight: 700; color: var(--red); font-size: 0.9rem; }
    .warn-desc { color: var(--text); font-size: 0.85rem; margin-top: 0.3rem; line-height: 1.5; }
    .warn-ctx { color: var(--muted); font-size: 0.75rem; margin-top: 0.4rem; font-style: italic; }

    .risk-item {
        background: rgba(255,214,0,0.05);
        border-left: 4px solid var(--yellow);
        border-radius: 0 10px 10px 0;
        padding: 0.8rem 1rem;
        margin-bottom: 0.7rem;
    }
    .risk-title { font-weight: 700; color: var(--yellow); font-size: 0.9rem; }

    .pro-item {
        background: rgba(0,255,136,0.05);
        border-left: 4px solid var(--green);
        border-radius: 0 10px 10px 0;
        padding: 0.8rem 1rem;
        margin-bottom: 0.7rem;
    }
    .pro-title { font-weight: 700; color: var(--green); font-size: 0.9rem; }

    .item-desc { color: var(--text); font-size: 0.85rem; margin-top: 0.3rem; line-height: 1.5; }

    /* ── HIGHLIGHTED TEXT ── */
    .highlight-danger { background: rgba(255,59,92,0.2); border-bottom: 2px solid var(--red); padding: 0 2px; border-radius: 3px; }
    .highlight-warn { background: rgba(255,214,0,0.2); border-bottom: 2px solid var(--yellow); padding: 0 2px; border-radius: 3px; }
    .highlight-good { background: rgba(0,255,136,0.15); border-bottom: 2px solid var(--green); padding: 0 2px; border-radius: 3px; }

    /* ── PROGRESS BAR ── */
    .stProgress > div > div {
        border-radius: 10px !important;
        height: 12px !important;
    }

    /* ── INPUTS ── */
    .stTextArea textarea, .stFileUploader {
        background: var(--card) !important;
        border: 1px solid var(--border) !important;
        border-radius: 12px !important;
        color: var(--text) !important;
        font-family: 'Sora', sans-serif !important;
    }
    .stSelectbox > div > div {
        background: var(--card) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
        color: var(--text) !important;
    }

    /* ── TABS ── */
    .stTabs [data-baseweb="tab-list"] {
        background: var(--bg2) !important;
        border-radius: 12px;
        gap: 4px;
        padding: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        color: var(--muted) !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 0.8rem !important;
    }
    .stTabs [aria-selected="true"] {
        background: var(--card) !important;
        color: var(--green) !important;
    }

    /* ── STEP BADGES ── */
    .step-row {
        display: flex;
        gap: 0.5rem;
        align-items: center;
        margin-bottom: 1.5rem;
        flex-wrap: wrap;
    }
    .step-badge {
        background: var(--bg3);
        border: 1px solid var(--border);
        border-radius: 20px;
        padding: 0.25rem 0.8rem;
        font-size: 0.7rem;
        font-weight: 600;
        color: var(--muted);
        letter-spacing: 0.5px;
    }
    .step-badge.active { border-color: var(--green); color: var(--green); background: rgba(0,255,136,0.08); }
    .step-arrow { color: var(--border); font-size: 0.8rem; }

    /* ── AUDIO ── */
    audio { 
        width: 100%; 
        border-radius: 10px;
        margin-top: 0.5rem;
    }

    /* ── DIVIDER ── */
    .glow-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, var(--green), transparent);
        margin: 1.5rem 0;
        opacity: 0.4;
    }

    /* ── LABEL fix ── */
    label, .stSelectbox label, .stTextArea label {
        color: var(--muted) !important;
        font-size: 0.8rem !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
    }

    /* Highlighted doc box */
    .doc-viewer {
        background: var(--bg3);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.2rem;
        font-size: 0.85rem;
        line-height: 1.8;
        max-height: 280px;
        overflow-y: auto;
        color: var(--text);
    }
    .doc-viewer::-webkit-scrollbar { width: 6px; }
    .doc-viewer::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

    /* ── FOOTER ── */
    .footer-steps {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1rem;
        margin-top: 2rem;
        padding-top: 1.5rem;
        border-top: 1px solid var(--border);
    }
    .footer-step { text-align: center; }
    .footer-step-icon { font-size: 1.5rem; margin-bottom: 0.3rem; }
    .footer-step-label { font-size: 0.75rem; font-weight: 700; color: var(--green); letter-spacing: 1px; }
    .footer-step-desc { font-size: 0.7rem; color: var(--muted); margin-top: 0.2rem; }

    /* Spinner override */
    .stSpinner > div { border-top-color: var(--green) !important; }
    </style>
    """, unsafe_allow_html=True)

# ─── SAMPLE DOCUMENTS ─────────────────────────────────────────────────────────
RENT_SAMPLE = """RENTAL AGREEMENT

This Rental Agreement is entered into between the Landlord (Owner) and the Tenant.

1. RENT: The monthly rent shall be Rs. 25,000. Every year starting from January, the Tenant hereby agrees to pay the Owner the monthly rent at an increase of 10% of monthly rent payable. The outstanding rent, if any, shall be paid by the Tenant accordingly.

2. USE OF PREMISES: The Tenant is allowed to use the Premises strictly for his business only and any violation in this regard will lead to termination of agreement and vacation of premises immediately without the refund of security.

3. TRANSFER: The Owner does not give the Tenant any estate, right or interest in the Premises. The Tenant shall not transfer the benefits of this Agreement or sub-let the premises to any other person.

4. FACILITIES: The agreed rent includes Air Conditioning and other maintenance charges for normal office working hours i.e. 10 hours between 9am and 7pm. The Tenant shall have to pay extra charges if the services for air-conditioning, janitorial, generators, lifts and sui gas are required on Sundays and holidays or beyond normal working hours.

5. DEFAULT: In case of default by Tenant, the Owner has the right to disconnect the services being provided to the Tenant under this contract such as disconnection of utilities, access control cards, RFID cards etc.

6. ARBITRATION: Any dispute arising under this Agreement shall be referred to arbitration. The decision of the arbitrator shall be final and binding on both parties.

7. SECURITY DEPOSIT: A security deposit of Rs. 75,000 shall be paid by the Tenant. The security deposit shall not be refunded if the Tenant vacates before the agreed term.

8. TERMINATION: The Owner reserves the right to terminate this agreement with 30 days notice. The Tenant must vacate immediately upon termination notice without any claim for damages."""

JOB_SAMPLE = """EMPLOYMENT CONTRACT

This Employment Contract is made between the Company (Employer) and the Employee.

1. POSITION: The Employee is hired as Software Developer on a probationary period of 6 months. During probation, the Employee may be terminated without notice or reason.

2. SALARY: Monthly salary of Rs. 50,000. The Company reserves the right to deduct salary for any performance issues at its sole discretion.

3. WORKING HOURS: The Employee shall work minimum 9 hours per day, 6 days per week. Overtime will NOT be compensated. Working on holidays may be required without additional pay.

4. NON-COMPETE: The Employee agrees not to work for any competitor for 2 years after leaving this company, in any city in Pakistan. Violation will result in legal action and penalty of Rs. 500,000.

5. CONFIDENTIALITY: All work produced by the Employee belongs to the Company. The Employee has no right to claim ownership of any project, code, or idea developed during employment.

6. TERMINATION: The Company may terminate employment at any time without cause during probation. After probation, 1 month notice is required from Employee but only 2 weeks from Employer.

7. LEAVES: The Employee is entitled to 10 days annual leave. Sick leave requires medical certificate. Unauthorized leave will result in salary deduction of 3x daily rate.

8. DISPUTES: Any dispute shall be resolved by Company's internal HR committee whose decision shall be final. Employee waives right to any external legal forum."""

# ─── HELPER FUNCTIONS ─────────────────────────────────────────────────────────
def extract_text_from_pdf(file_bytes):
    """Extract text from PDF using PyMuPDF."""
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text() + "\n"
        return text.strip()
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

def extract_text_from_image(file_bytes):
    """Extract text from image using Tesseract OCR."""
    try:
        img = Image.open(io.BytesIO(file_bytes))
        text = pytesseract.image_to_string(img, lang='eng+urd')
        return text.strip()
    except Exception as e:
        return f"Error reading image: {str(e)}"

def clean_text(text):
    """Clean and normalize extracted text."""
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)\'\"\@\#\%\/\&]', '', text)
    return text.strip()

def analyze_with_groq(text, language_name, groq_api_key):
    """Send text to Groq for legal analysis."""
    import httpx
    http_client = httpx.Client()
    client = Groq(api_key=groq_api_key, http_client=http_client)
    
    lang_instruction = f"Respond ENTIRELY in {language_name}." if language_name != "English" else "Respond in English."
    
    prompt = f"""You are an expert legal analyst. Analyze this legal document and provide a comprehensive analysis.

{lang_instruction}

DOCUMENT TEXT:
{text[:4000]}

Return your analysis as a JSON object with this EXACT structure:
{{
  "fairness_score": <number 0-100>,
  "risk_level": "<HIGH|MEDIUM|LOW>",
  "recommendation": "<AVOID|CAREFUL|SAFE>",
  "recommendation_text": "<full recommendation sentence>",
  "summary": "<2-3 sentence simple summary in plain language>",
  "warnings": [
    {{"title": "<warning title>", "description": "<explanation>", "context": "<relevant quote from document>"}}
  ],
  "risks": [
    {{"title": "<risk title>", "description": "<explanation>"}}
  ],
  "pros": [
    {{"title": "<benefit title>", "description": "<explanation>"}}
  ],
  "voice_summary": "<A 3-4 sentence spoken summary suitable for text-to-speech, explaining key findings in simple everyday language>",
  "highlighted_phrases": {{
    "danger": ["<phrase1>", "<phrase2>"],
    "warning": ["<phrase1>"],
    "benefit": ["<phrase1>"]
  }}
}}

SCORING GUIDE:
- 0-30: Very unfair, dangerous contract (HIGH RISK → AVOID)  
- 31-60: Mixed, has risky clauses (MEDIUM RISK → CAREFUL)
- 61-100: Mostly fair (LOW RISK → SAFE)

Be thorough. Find ALL dangerous clauses. Focus on: no-refund clauses, one-sided termination, excessive penalties, non-compete, arbitration traps, hidden charges.

Return ONLY the JSON object, no markdown, no explanation."""

    response = client.chat.completions.create(
       model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=2500,
    )
    
    raw = response.choices[0].message.content.strip()
    # Clean JSON
    raw = re.sub(r'^```json\s*', '', raw)
    raw = re.sub(r'^```\s*', '', raw)
    raw = re.sub(r'\s*```$', '', raw)
    return json.loads(raw)

def generate_voice(text, lang_code):
    """Generate TTS audio and return base64."""
    try:
        tts = gTTS(text=text, lang=lang_code, slow=False)
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        audio_b64 = base64.b64encode(buf.read()).decode()
        return audio_b64
    except Exception as e:
        return None

def highlight_document(text, phrases):
    """Apply color highlights to document text."""
    result = text
    for phrase in phrases.get("danger", []):
        if phrase and len(phrase) > 3:
            escaped = re.escape(phrase)
            result = re.sub(f'({escaped})', r'<span class="highlight-danger">\1</span>', result, flags=re.IGNORECASE)
    for phrase in phrases.get("warning", []):
        if phrase and len(phrase) > 3:
            escaped = re.escape(phrase)
            result = re.sub(f'({escaped})', r'<span class="highlight-warn">\1</span>', result, flags=re.IGNORECASE)
    for phrase in phrases.get("benefit", []):
        if phrase and len(phrase) > 3:
            escaped = re.escape(phrase)
            result = re.sub(f'({escaped})', r'<span class="highlight-good">\1</span>', result, flags=re.IGNORECASE)
    return result

def get_score_color(score):
    if score < 30: return "#ff3b5c"
    if score < 60: return "#ffd600"
    return "#00ff88"

# ─── MAIN APP ─────────────────────────────────────────────────────────────────
def main():
    load_css()

    # ── Init session state ──
    if "doc_text_input" not in st.session_state:
        st.session_state["doc_text_input"] = ""
    if "analysis" not in st.session_state:
        st.session_state["analysis"] = None
    if "doc_text" not in st.session_state:
        st.session_state["doc_text"] = ""
    if "selected_lang" not in st.session_state:
        st.session_state["selected_lang"] = "English"

    # Language selector (top right)
    top_cols = st.columns([3, 1])
    with top_cols[1]:
        selected_lang = st.selectbox(
            "🌍",
            list(LANGUAGES.keys()),
            label_visibility="collapsed",
            key="lang_select"
        )

    ui = UI_STRINGS.get(selected_lang, UI_STRINGS["English"])
    lang_info = LANGUAGES[selected_lang]

    # Hero
    st.markdown(f"""
    <div class="hero">
        <div class="hero-badge">AI-POWERED LEGAL PROTECTION</div>
        <h1 class="hero-title">{ui['title']}</h1>
        <p class="hero-sub">{ui['subtitle']}</p>
    </div>
    """, unsafe_allow_html=True)

    # API Key
    groq_api_key = os.environ.get("GROQ_API_KEY", "")
    if not groq_api_key:
        with st.expander("🔑 Enter Groq API Key", expanded=True):
            groq_api_key = st.text_input(
                "Groq API Key", type="password",
                placeholder="gsk_...", key="api_key_input"
            )
            st.markdown("[Get free key at console.groq.com](https://console.groq.com)", unsafe_allow_html=True)

    # ── INPUT SECTION ──
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown(f'<div class="card-title">📥 {ui["upload_label"]}</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        uploaded = st.file_uploader(
            ui["upload_help"],
            type=["pdf", "png", "jpg", "jpeg", "txt"],
            label_visibility="visible",
            key="file_uploader"
        )

    with col2:
        pasted_text = st.text_area(
            ui["paste_label"],
            value=st.session_state["doc_text_input"],
            placeholder=ui["paste_placeholder"],
            height=140,
            key="pasted_area"
        )

    # ── BUTTONS ROW: Analyze | Sample | Clear ──
    bcol1, bcol2, bcol3 = st.columns([2, 1, 1])
    with bcol1:
        st.markdown('<div class="analyze-btn">', unsafe_allow_html=True)
        analyze_clicked = st.button(ui["analyze_btn"], use_container_width=True, key="analyze_btn")
        st.markdown('</div>', unsafe_allow_html=True)
    with bcol2:
        if st.button("📄 Try Sample Contract", use_container_width=True, key="sample_btn"):
            st.session_state["doc_text_input"] = RENT_SAMPLE
            st.session_state["analysis"] = None
            st.session_state["doc_text"] = ""
            st.rerun()
    with bcol3:
        if st.button(ui["clear_btn"], use_container_width=True, key="clear_btn"):
            st.session_state["doc_text_input"] = ""
            st.session_state["analysis"] = None
            st.session_state["doc_text"] = ""
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

    # ── ANALYSIS LOGIC ──
    if analyze_clicked:
        # Get API key (from env or from text input widget)
        if not groq_api_key:
            groq_api_key = st.session_state.get("api_key_input", "")
        if not groq_api_key:
            st.error("🔑 Please enter your Groq API key first!")
            st.stop()

        doc_text = ""

        with st.spinner("📖 Reading your document..."):
            if uploaded is not None:
                file_bytes = bytes(uploaded.read())
                if uploaded.type == "application/pdf":
                    doc_text = extract_text_from_pdf(file_bytes)
                elif uploaded.type == "text/plain":
                    doc_text = file_bytes.decode("utf-8", errors="ignore")
                else:
                    doc_text = extract_text_from_image(file_bytes)
            elif pasted_text and pasted_text.strip():
                doc_text = pasted_text.strip()
            elif st.session_state["doc_text_input"].strip():
                doc_text = st.session_state["doc_text_input"].strip()

        if not doc_text or len(doc_text) < 50:
            st.warning("⚠️ No document found! Please upload a file, paste text, or click 'Try Sample Contract' first.")
            st.stop()

        doc_text = clean_text(doc_text)
        st.session_state["doc_text"] = doc_text
        st.session_state["selected_lang"] = selected_lang

        with st.spinner("🧠 AI is analyzing legal clauses... (10–20 seconds)"):
            try:
                analysis = analyze_with_groq(doc_text, selected_lang, groq_api_key)
                st.session_state["analysis"] = analysis
            except json.JSONDecodeError as e:
                st.error(f"⚠️ AI response error — please try again. Detail: {str(e)}")
                st.stop()
            except Exception as e:
                st.error(f"⚠️ API Error: {str(e)}")
                st.stop()

        st.success(ui["done_step"])
        st.rerun()

    # ── DISPLAY RESULTS ──
    if st.session_state.get("analysis") is not None:
        analysis = st.session_state["analysis"]
        doc_text = st.session_state.get("doc_text", "")
        curr_lang = st.session_state.get("selected_lang", "English")
        ui = UI_STRINGS.get(curr_lang, UI_STRINGS["English"])
        lang_info = LANGUAGES.get(curr_lang, LANGUAGES["English"])

        st.markdown('<div class="glow-divider"></div>', unsafe_allow_html=True)

        score = analysis.get("fairness_score", 0)
        risk = analysis.get("risk_level", "HIGH")
        rec = analysis.get("recommendation", "AVOID")
        score_color = get_score_color(score)

        # ── TOP ROW: Score + Recommendation ──
        lcol, rcol = st.columns([1, 2], gap="large")
        
        with lcol:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(f'<div class="card-title">{ui["fairness"]}</div>', unsafe_allow_html=True)
            
            risk_class = "risk-high" if risk == "HIGH" else ("risk-medium" if risk == "MEDIUM" else "risk-low")
            risk_label = ui["high_risk"] if risk == "HIGH" else (ui["medium_risk"] if risk == "MEDIUM" else ui["low_risk"])
            
            st.markdown(f"""
            <div class="score-ring">
                <div class="score-number" style="color:{score_color}">{score}</div>
                <div class="score-label">/ 100</div>
                <div class="risk-badge {risk_class}">{risk_label}</div>
            </div>
            """, unsafe_allow_html=True)
            
            progress_val = score / 100
            st.progress(progress_val)
            st.markdown('</div>', unsafe_allow_html=True)

        with rcol:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(f'<div class="card-title">{ui["recommendation"]}</div>', unsafe_allow_html=True)
            
            rec_class = "rec-avoid" if rec == "AVOID" else ("rec-careful" if rec == "CAREFUL" else "rec-safe")
            rec_text_key = "avoid" if rec == "AVOID" else ("careful" if rec == "CAREFUL" else "safe")
            
            st.markdown(f'<div class="{rec_class}">{ui[rec_text_key]}</div>', unsafe_allow_html=True)
            
            st.markdown(f"""
            <p style="color: var(--muted); font-size: 0.85rem; margin-top: 0.8rem; line-height: 1.6;">
                {analysis.get('recommendation_text', '')}
            </p>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # ── SUMMARY ──
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(f'<div class="card-title">{ui["summary"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<p style="line-height:1.8; color: var(--text);">{analysis.get("summary","")}</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # ── TABS: Warnings / Risks / Pros / Document ──
        tab1, tab2, tab3, tab4 = st.tabs([
            f"🚨 {ui['warnings']}",
            f"⚠️ {ui['risks']}",
            f"✅ {ui['pros']}",
            "📄 Document View"
        ])

        with tab1:
            warnings = analysis.get("warnings", [])
            if warnings:
                for w in warnings:
                    st.markdown(f"""
                    <div class="warn-item">
                        <div class="warn-title">🚨 {w.get('title','')}</div>
                        <div class="warn-desc">{w.get('description','')}</div>
                        <div class="warn-ctx">📍 {w.get('context','')[:120]}...</div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No major warnings found.")

        with tab2:
            risks = analysis.get("risks", [])
            if risks:
                for r in risks:
                    st.markdown(f"""
                    <div class="risk-item">
                        <div class="risk-title">⚠️ {r.get('title','')}</div>
                        <div class="item-desc">{r.get('description','')}</div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No significant risks found.")

        with tab3:
            pros = analysis.get("pros", [])
            if pros:
                for p in pros:
                    st.markdown(f"""
                    <div class="pro-item">
                        <div class="pro-title">✅ {p.get('title','')}</div>
                        <div class="item-desc">{p.get('description','')}</div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No clear benefits found for the user.")

        with tab4:
            if doc_text:
                highlighted = highlight_document(
                    doc_text[:3000],
                    analysis.get("highlighted_phrases", {})
                )
                st.markdown(f"""
                <div style="font-size:0.75rem; color: var(--muted); margin-bottom: 0.5rem;">
                    🔴 Danger &nbsp;&nbsp; 🟡 Review &nbsp;&nbsp; 🟢 Benefit
                </div>
                <div class="doc-viewer">{highlighted}</div>
                """, unsafe_allow_html=True)

        # ── VOICE + EXPORT ──
        st.markdown('<div class="card" style="margin-top:1rem">', unsafe_allow_html=True)
        vcol1, vcol2, vcol3 = st.columns([1, 1, 2])
        
        with vcol1:
            if st.button(ui["voice_btn"], use_container_width=True):
                with st.spinner(ui["voice_playing"]):
                    voice_text = analysis.get("voice_summary", analysis.get("summary", ""))
                    audio_b64 = generate_voice(voice_text, lang_info["gtts_code"])
                    if audio_b64:
                        audio_html = f'<audio controls autoplay><source src="data:audio/mp3;base64,{audio_b64}" type="audio/mp3"></audio>'
                        st.markdown(audio_html, unsafe_allow_html=True)
                    else:
                        st.error("Voice generation failed. Check your internet connection.")

        with vcol2:
            report_text = f"""LEGAL LENS AI REPORT
{'='*40}
Fairness Score: {score}/100
Risk Level: {risk}
Recommendation: {rec}

SUMMARY:
{analysis.get('summary','')}

WARNINGS ({len(analysis.get('warnings',[]))}):
""" + "\n".join([f"• {w['title']}: {w['description']}" for w in analysis.get('warnings',[])]) + f"""

RISKS ({len(analysis.get('risks',[]))}):
""" + "\n".join([f"• {r['title']}: {r['description']}" for r in analysis.get('risks',[])]) + f"""

BENEFITS ({len(analysis.get('pros',[]))}):
""" + "\n".join([f"• {p['title']}: {p['description']}" for p in analysis.get('pros',[])])
            
            st.download_button(
                "📥 Download Report",
                data=report_text,
                file_name="legal_lens_report.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        st.markdown('</div>', unsafe_allow_html=True)

    # ── FOOTER ──
    st.markdown("""
    <div class="footer-steps">
        <div class="footer-step">
            <div class="footer-step-icon">📄</div>
            <div class="footer-step-label">Input</div>
            <div class="footer-step-desc">PDF, Image, Camera, or Text</div>
        </div>
        <div class="footer-step">
            <div class="footer-step-icon">🔍</div>
            <div class="footer-step-label">OCR</div>
            <div class="footer-step-desc">Reads & extracts document text</div>
        </div>
        <div class="footer-step">
            <div class="footer-step-icon">🧠</div>
            <div class="footer-step-label">AI Analysis</div>
            <div class="footer-step-desc">Finds traps, pros & risks</div>
        </div>
        <div class="footer-step">
            <div class="footer-step-icon">🔊</div>
            <div class="footer-step-label">Output</div>
            <div class="footer-step-desc">Score, advice & voice in your language</div>
        </div>
    </div>
    <p style="text-align:center; color: var(--muted); font-size: 0.7rem; margin-top: 1.5rem; padding-bottom: 1rem;">
        ⚖️ Legal Lens AI · Built for Hackathon · Not a substitute for professional legal advice
    </p>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
