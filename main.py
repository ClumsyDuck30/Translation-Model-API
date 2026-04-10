from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import asyncio
import model
import logging
from langdetect import detect, LangDetectException
import exceptions
import re

logging.basicConfig(level=logging.WARNING)

app = FastAPI(title="API Translation System")

app.add_exception_handler(
    exceptions.RequestValidationError, exceptions.custom_validation_exception_handler
)

# CORS : Cross-Origin Resource Sharing <> Same-Origin Policy
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================================
# LOAD MODEL
# ================================
try:
    logging.info("Loading model, please wait...")
    translator = model.TranslationModel("./config.yaml")
    logging.info("Model loaded successfully!")
except Exception as e:
    logging.error(f"Error in model initiation: {e}")
    translator = None


# ================================
# SYNCHRONOUS INFERENCE
# ================================
def translate_sync(text: str) -> str:
    """This function wraps the call to the AI model to handle internal errors."""
    if translator is None:
        raise RuntimeError("The model was not loaded successfully.")
    result = translator(text)
    return result


# ================================
# GET METHOD
# ================================
@app.get("/")
async def root():
    """GET /: Return the system information"""
    return {
        "system_name": "API translation system",
        "model": "Helsinki-NLP/opus-mt-en-vi",
        "description": "Machine translation API system from English to Vietnamese",
    }


# ================================
# GET HEALTH METHOD
# ================================
@app.get("/health")
async def health_check():
    """GET /health: Check system status"""
    if translator is None:
        raise HTTPException(
            status_code=503,
            detail="Service Unavailable: The AI model is currently unavailable or failed to be initialized.",
        )
    return {"status_code": "ok", "message": "The system is active."}


# ================================
# POST METHOD
# ================================
@app.post("/predict")
async def predict(request: model.TranslationRequest):
    """POST /predict: Receive text data and return JSON translation."""

    # ---------- PREFIX HANDLE AND CLEAN INPUT TEXT -----------
    original_text = request.text.strip()
    if not re.search(r"[a-zA-Z]", original_text):
        raise exceptions.NoEnglishLettersException()

    clean_text = re.sub(r"[^\w\s]", " ", original_text)

    if not clean_text.split() or clean_text == "":
        raise exceptions.EmptyTextException()

    word_count = len(clean_text.strip().split())

    # ---------- HANDLE TOO LONG INPUT -----------
    if word_count > 1500:
        raise HTTPException(status_code=400, detail="The input text is too long")

    # ---------- DETECT LANGUAGE -----------
    elif word_count > 2:
        try:
            detected_lang = detect(clean_text)
            if detected_lang != "en":
                raise exceptions.UnsupportedLanguageException(
                    detected_lang=detected_lang
                )
        except LangDetectException:
            raise exceptions.LanguageDetectionException()
    else:
        logging.info(
            f"Bypassed language detection for short text ({word_count} words): '{request.text}'"
        )

    # ---------- THREAD POOL -----------
    loop = asyncio.get_running_loop()
    try:
        translated_text = await asyncio.wait_for(
            loop.run_in_executor(None, translate_sync, original_text), timeout=15.0
        )

        return {
            "status": "success",
            "data": {"source_text": request.text, "translated_text": translated_text},
        }

    except asyncio.TimeoutError:
        logging.error("Inference timeout.")
        raise exceptions.InferenceTimeoutException()

    except Exception as e:
        logging.error(f"Internal inference error: {e}")
        raise exceptions.InferenceInternalException()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
