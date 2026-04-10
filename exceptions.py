from fastapi import Request, status, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


# ===============================================
# OVERRIDE VALIDATION ERROR HANDLER (ERROR 422)
# ===============================================
async def custom_validation_exception_handler(
    request: Request, exc: RequestValidationError
):
    """Function to reduce error input that too long"""
    errors = exc.errors()
    clean_errors = []

    for err in errors:
        clean_errors.append(
            {"loc": err.get("loc"), "msg": err.get("msg"), "type": err.get("type")}
        )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": clean_errors},
    )


# ======================================
# BUSINESS LOGIC EXCEPTIONS (ERROR 400)
# ======================================
class EmptyTextException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Input text cannot be empty or contain only spaces.",
        )


# ======================================
# DETECT INPUT LANGUAGE OTHER ENGLISH
# ======================================
class UnsupportedLanguageException(HTTPException):
    def __init__(self, detected_lang: str = None):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Current model only supports translating from English (en) to Vietnamese (vi). Expected English ('en'), but detected '{detected_lang}'.",
        )


class NoEnglishLettersException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Input text must contain at least one valid English letter.",
        )


class LanguageDetectionException(HTTPException):
    def __init__(self):
        detail_msg = "Could not detect the language of the input text. Please provide valid English text."

        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail_msg)


class InferenceTimeoutException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Inference request timed out. The input text might be too complex or the server is overloaded.",
        )


class InferenceInternalException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal Server Error during model inference. Please check your input.",
        )
