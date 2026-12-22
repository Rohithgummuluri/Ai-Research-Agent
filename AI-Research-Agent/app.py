
import os
from io import BytesIO

from flask import Flask, render_template, request
from dotenv import load_dotenv
from pypdf import PdfReader
from werkzeug.exceptions import RequestEntityTooLarge

from services.research_engine import run_research
from services.ai_service import summarize_text

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB


@app.get("/health")
def health():
    return {"status": "ok"}


@app.errorhandler(RequestEntityTooLarge)
def file_too_large(error):
    return render_template(
        "index.html",
        result=None,
        error="PDF is too large. Please upload a PDF below 10 MB.",
        mode="text",
        query=""
    ), 413


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    mode = "text"
    query = ""

    if request.method == "POST":
        mode = request.form.get("mode", "text")
        query = request.form.get("query", "").strip()

        uploaded_file = request.files.get("pdf_file")

        try:
            # PDF upload and summarization
            if uploaded_file and uploaded_file.filename:
                if not uploaded_file.filename.lower().endswith(".pdf"):
                    error = "Please upload a valid PDF file."
                else:
                    pdf_reader = PdfReader(
                        BytesIO(uploaded_file.read())
                    )

                    extracted_text = ""

                    for page in pdf_reader.pages:
                        extracted_text += page.extract_text() or ""

                    extracted_text = extracted_text.strip()

                    if not extracted_text:
                        error = (
                            "No readable text found in this PDF. "
                            "It may be a scanned document."
                        )
                    else:
                        result = summarize_text(extracted_text[:12000])

            # Existing text and research functionality
            elif not query:
                error = "Please enter some text or a research topic."

            elif mode == "research":
                result = run_research(query)

            else:
                result = summarize_text(query)

        except Exception as exc:
            app.logger.exception("Analysis failed")
            error = f"Analysis failed: {exc}"

    return render_template(
        "index.html",
        result=result,
        error=error,
        mode=mode,
        query=query
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(
        host="127.0.0.1",
        port=port,
        debug=os.getenv("FLASK_DEBUG", "0") == "1"
    )
