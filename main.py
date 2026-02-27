import sys
import traceback
import re
from io import StringIO
from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# -----------------------------
# FastAPI App
# -----------------------------
app = FastAPI()

# Enable CORS (Required)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# Request & Response Models
# -----------------------------
class CodeRequest(BaseModel):
    code: str


class CodeResponse(BaseModel):
    error: List[int]
    result: str


# -----------------------------
# Tool Function
# -----------------------------
def execute_python_code(code: str) -> dict:
    """
    Execute Python code and return exact output.
    """

    old_stdout = sys.stdout
    sys.stdout = StringIO()

    try:
        exec(code)
        output = sys.stdout.getvalue()
        return {"success": True, "output": output}

    except Exception:
        output = traceback.format_exc()
        return {"success": False, "output": output}

    finally:
        sys.stdout = old_stdout


# -----------------------------
# Error Line Extractor
# -----------------------------
def extract_error_lines(traceback_text: str) -> List[int]:
    """
    Extract error line numbers directly from traceback.
    """

    matches = re.findall(r'File "<string>", line (\d+)', traceback_text)
    return [int(line) for line in matches]


# -----------------------------
# Endpoint
# -----------------------------
@app.post("/code-interpreter", response_model=CodeResponse)
def code_interpreter(request: CodeRequest):

    execution = execute_python_code(request.code)

    # If success → return output directly
    if execution["success"]:
        return {
            "error": [],
            "result": execution["output"]
        }

    # If error → extract line numbers
    error_lines = extract_error_lines(execution["output"])

    return {
        "error": error_lines,
        "result": execution["output"]
    }