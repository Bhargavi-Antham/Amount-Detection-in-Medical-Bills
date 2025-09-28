# AI-Powered Amount Detection in Medical Documents

### Focus Areas: OCR → Numeric Normalization → Context Classification

## Table of Contents

1) Project Overview

2) Architecture

3) Setup Instructions

4) API Endpoints & Error Handling / Guardrails

5) Sample Requests (curl & Postman)


## Project Overview

This service extracts financial amounts from medical bills or receipts (typed or scanned). It handles OCR errors, digit corrections, context-based classification, and produces structured JSON output with provenance.

## Pipeline Steps:

1) OCR / Text Extraction
Extracts raw numeric tokens from images or text inputs. Handles noisy or partially visible documents.

2) Normalization
Corrects OCR misreads (e.g., O → 0, l → 1) and converts tokens to numeric values.

3) Classification by Context
Labels amounts based on surrounding keywords (total_bill, paid, due, discount).

4) Final Output
Returns structured JSON with labeled amounts, currency, source provenance, and status.

## Architecture
app.py               # FastAPI main application
src/
 ├─ ocr_utils.py     # Handles OCR using Tesseract & EasyOCR
 ├─ extract.py       # Extracts raw numeric tokens with provenance
 ├─ normalize.py     # Corrects OCR errors and normalizes numbers
 ├─ classify.py      # Classifies amounts by context keywords
 └─ final.py         # Assembles final JSON output


### Flow:

Input (text or image)
       │
       ▼
  get_lines()  → splits text / calls OCR
       │
       ▼
 extract_from_lines()  → raw tokens + currency + provenance
       │
       ▼
 normalize_tokens()    → normalized amounts
       │
       ▼
 classify_tokens()    → type-labeled amounts
       │
       ▼
assemble_final()      → final JSON with provenance & status

## Setup Instructions

--> Clone Repository

git clone <repo-url>
cd <repo-folder>


--> Create Virtual Environment

python -m venv venv
venv\Scripts\activate      # Windows


--> Install Dependencies

pip install -r requirements.txt

Dependencies include:
fastapi, uvicorn, pytesseract, easyocr, opencv-python, numpy

--> Install Tesseract OCR

Windows: Download installer from Tesseract GitHub


### Run API locally

uvicorn app:app --reload


### Expose via ngrok

ngrok http 8000

## API Endpoints

All endpoints support either text or image file upload.

Endpoint	Description	Output Example
/extract	Extract raw numeric tokens + currency hint	
{"raw_tokens": ["1200","1000","200","10%"], "currency_hint":"INR","confidence":0.95}

/normalize	Normalize numeric tokens	
{"normalized_amounts":[1200,1000,200,10],"normalization_confidence":0.95}

/classify	Label amounts by context	
{"amounts":[{"type":"total_bill","value":1200}, ...],"confidence":0.9}

/final	Return full structured output with provenance
	{"currency":"INR","amounts":[{"type":"total_bill","value":1200,"source":"text: 'Total: INR 1200'"}],"status":"ok"}

## Guardrail / Exit Condition:

If no amounts are detected, every endpoint returns:

{"status":"no_amounts_found","reason":"document too noisy"}

OCR errors are handled via try/except in ocr_utils.py.

Deduplication of tokens is applied to avoid repeated values in final output.


## Sample Requests
### Using curl

curl -X POST "http://127.0.0.1:8000/final" 
 -F "file=@data/sample_bill1.png"

curl -X POST "http://127.0.0.1:8000/final" 
 -F "file=@data/sample_bill2.png"





