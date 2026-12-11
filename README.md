# Legal Lens AI

**An AI-powered legal document analysis tool designed to make legal agreements easier to understand, evaluate, and interpret.**

[**Live Demo**](https://mariamtahir-legallensai.hf.space.)

## Overview

Legal Lens AI is an AI-powered application that analyzes legal documents and identifies potentially unfair clauses, contractual risks, warnings, and benefits.

The application uses Large Language Models (LLMs) to generate accessible legal insights, helping users better understand complex legal language and make more informed decisions.

It supports document uploads and direct text input, with multilingual analysis and voice-based summaries.

## Key Features

- **Document Analysis:** Upload PDF, PNG, JPG, JPEG, or TXT files, or paste document text directly.
- **AI-Powered Insights:** Analyze legal documents using Groq's LLM API.
- **Fairness Score:** Evaluate the overall fairness of a document on a scale of 0–100.
- **Risk Assessment:** Classify documents into High, Medium, and Low risk levels.
- **Clause Detection:** Identify potentially unfair clauses, contractual warnings, and risks.
- **Benefits Identification:** Highlight favorable clauses and potential advantages.
- **Document Highlighting:** Visually distinguish dangerous, warning, and beneficial phrases.
- **Multilingual Support:** Generate analysis in English, Urdu, Hindi, Arabic, French, and Spanish.
- **Voice Summaries:** Convert AI-generated summaries into speech.
- **Report Export:** Download analysis results as a text report.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application framework |
| Groq API | LLM-powered legal document analysis |
| Llama 3.3 70B Versatile | Language model |
| PyMuPDF | PDF text extraction |
| Tesseract OCR | Text extraction from images |
| Pillow | Image processing |
| gTTS | Text-to-speech generation |
| HTML & CSS | Interface styling |

## Application Workflow

1. Upload a legal document or paste its text.
2. Select the preferred analysis language.
3. Provide a Groq API key.
4. Initiate the analysis.
5. Review the generated fairness score, risk assessment, warnings, risks, and benefits.
6. Explore highlighted document clauses.
7. Generate a voice summary or download the analysis report.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/LegalLensAI.git
cd LegalLensAI
```

### 2. Create a Virtual Environment (Optional)

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Tesseract OCR

Install Tesseract OCR and ensure it is accessible in your system PATH.

The application also requires the relevant language data packages for English and Urdu OCR.

### 5. Configure the Groq API Key

Obtain an API key from [Groq Console](https://console.groq.com/).

Set the environment variable:

**Windows CMD:**

```bash
set GROQ_API_KEY=your_api_key_here
```

Alternatively, enter your API key directly into the application when prompted.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will start locally and provide a URL to access the interface.

## Project Structure

```text
LegalLensAI/
│
├── app.py
├── requirements.txt
├── packages.txt
├── README.md
└── .gitattributes
```

## Deployment

The application is deployed using Hugging Face Spaces.

**Live Application:**  
https://huggingface.co/spaces/mariamtahir/LegalLensAI

## Important Disclaimer

Legal Lens AI is an AI-assisted document analysis tool intended for informational and educational purposes only. It does not provide professional legal advice, establish an attorney-client relationship, or replace consultation with a qualified legal professional.

AI-generated assessments may contain inaccuracies and should be independently verified before making legal or contractual decisions.

## License

This project is released under the MIT License.

---

**Developed as an AI-powered solution to make legal document analysis more accessible and understandable.**
