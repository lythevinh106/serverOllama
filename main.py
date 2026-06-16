from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from schemas import OcrResponse, ErrorResponse
from ocr_service import OcrService
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Ollama Qwen2.5-VL OCR Server",
    description="API for extracting Vietnamese Purchase Orders (PO) into Markdown and HTML tables.",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/v1/extract-po", response_model=OcrResponse, responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}})
async def extract_po(file: UploadFile = File(...)):
    """
    Upload a Purchase Order (PDF or Image) to extract tabular data and markdown structure.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")
        
    logger.info(f"Received file: {file.filename} (content_type: {file.content_type})")
    
    try:
        file_bytes = await file.read()
        extracted_markdown = OcrService.process_file(file_bytes, file.filename)
        return OcrResponse(markdown_content=extracted_markdown)
    except Exception as e:
        logger.error(f"Error processing {file.filename}: {e}")
        return ErrorResponse(error=str(e))
