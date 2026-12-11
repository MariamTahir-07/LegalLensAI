Legal Lens AI
Legal Lens AI is an AI-powered legal document analyzer built with Streamlit. It helps users understand contracts and other legal documents by generating plain-language summaries, highlighting potential concerns, and presenting an AI-generated fairness score and recommendation.
<p align="center">
  <a href="https://huggingface.co/spaces/mariamtahir/LegalLensAI"><strong>View the Live Application on Hugging Face</strong></a>
</p>Features
- Document input: Upload PDF, JPG, JPEG, PNG, or TXT files, or paste document text directly.
- Text extraction: Extract text from PDFs with PyMuPDF and from images with Tesseract OCR.
- AI-powered analysis: Uses the Groq API with the llama-3.3-70b-versatile model to analyze document text.
- Fairness and risk assessment: Generates a fairness score, risk level, and recommendation.
- Clear findings: Presents a plain-language summary, potentially concerning clauses, risks or review points, and potential benefits.
- Highlighted clauses: Highlights phrases identified as potentially dangerous, requiring review, or beneficial.
- Multilingual output: Supports English, Urdu, Hindi, Arabic, French, and Spanish for analysis output.
- Voice explanation: Generates an audio explanation using Google Text-to-Speech (gTTS).
- Report export: Allows users to download the generated analysis as a text report.
Tech Stack
- Python
- Streamlit – interactive web application
- Groq API – LLM-powered document analysis
- Llama 3.3 70B Versatile – language model used for analysis
- PyMuPDF – PDF text extraction
- Tesseract OCR / pytesseract – image text extraction
- gTTS – text-to-speech generation
- Pillow – image handling
Project Structure
LegalLensAI/
├── app.py             # Streamlit application
├── requirements.txt   # Python dependencies
├── packages.txt       # System packages for deployment
└── README.md          # Project documentation
Run Locally
1. Clone the repository
git clone https://github.com/USERNAME/REPOSITORY-NAME.git
cd REPOSITORY-NAME
Replace the URL and directory name with your GitHub repository details.
2. Create and activate a virtual environment (recommended)
python -m venv .venv
On Windows:
.venv\Scripts\activate
On macOS/Linux:
source .venv/bin/activate
3. Install Python dependencies
pip install -r requirements.txt
4. Install required system packages
Tesseract OCR must also be installed on your machine and available on your system PATH. The packages.txt file lists the system packages used by the deployment environment:
tesseract-ocr
tesseract-ocr-urd
tesseract-ocr-hin
tesseract-ocr-ara
libgl1
For Windows, install a compatible Tesseract OCR distribution separately and ensure the executable is available to the application. The image OCR code currently requests the eng+urd language data.
5. Configure your Groq API key
Create an API key from the Groq Console.

Set it as an environment variable before starting the application.

Windows PowerShell:
$env:GROQ_API_KEY="your_groq_api_key"
Windows CMD:
set GROQ_API_KEY=your_groq_api_key
macOS/Linux:
export GROQ_API_KEY="your_groq_api_key"
Alternatively, the application provides an input field for entering the API key at runtime.
6. Start the application
streamlit run app.py
Streamlit will display a local URL in your terminal, usually http://localhost:8501.
Environment Variables
Variable	Purpose
GROQ_API_KEY	API key used to access the Groq language model


Keep API keys private. Do not commit them to GitHub or include them in screenshots, logs, or public files.
Disclaimer
Legal Lens AI provides AI-generated information to help users review and understand legal documents. It is not a substitute for a qualified lawyer or professional legal advice. AI-generated scores, risk labels, summaries, and recommendations may be incomplete or inaccurate. Have important legal documents reviewed by a qualified legal professional before making decisions or signing.
Deployment
The application is deployed on Hugging Face Spaces.

Live Application: https://huggingface.co/spaces/mariamtahir/LegalLensAI
License
The Hugging Face Space configuration currently specifies the MIT License. Include the corresponding LICENSE file in this repository if you intend to distribute the project under that license.
