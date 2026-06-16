import fitz  # PyMuPDF
import ollama
import os
import uuid
import logging

logger = logging.getLogger(__name__)

# System prompt from user's request
QWEN_OCR_PROMPT = """You are an expert AI Document OCR and Data Extraction Specialist. Analyze the attached Vietnamese Purchase Order (PO) image and strictly perform the following tasks:

1. **Global Table Formatting:** WHENEVER you encounter data arranged in a grid, boxes, rows/columns, or tabular format anywhere in the image (including top header blocks like Order No/Date, address blocks like Ordered By/Delivered To, the main Product List, and bottom Financial Totals), you MUST extract and format them strictly as HTML `<table>` elements matching the visual layout. DO NOT use markdown bullet points for grid-like or boxed data.
2. **Vietnamese Language Correction:** Ensure 100% accuracy for Vietnamese diacritics (dấu tiếng Việt). Automatically correct merged words, typos, or missing accents based on context. Do not translate the content into English; keep it in Vietnamese.
3. **Product List & Table Details:** For the tables, preserve the original columns perfectly. Properly handle any merged rows or columns (e.g. Subtotal, VAT, Grand Total) using correct 'colspan' or 'rowspan' attributes.
4. **Text Extraction:** For any remaining free-flowing text (not in boxes/grids), format it using clean Markdown headers (##) and paragraphs.
5. **Data Integrity:** Extract all numerical data, barcodes, quantities, unit prices, and financial totals exactly as they appear with absolute precision.

Output Constraint: Return ONLY the final output (Markdown and HTML tables). Do not include any conversational filler, introductory remarks, or markdown code block backticks (```) around the entire response."""


class OcrService:
    @staticmethod
    def process_file(file_bytes: bytes, filename: str) -> str:
        """
        Process the uploaded file. If it's a PDF, convert the first page to PNG.
        Then send it to Ollama model for extraction.
        """
        temp_image_path = f"temp_{uuid.uuid4().hex}.png"
        temp_pdf_path = f"temp_{uuid.uuid4().hex}.pdf"
        
        try:
            # Check if PDF or Image based on extension
            if filename.lower().endswith('.pdf'):
                logger.info(f"Converting PDF {filename} to image...")
                # Write pdf bytes to temp file
                with open(temp_pdf_path, "wb") as f:
                    f.write(file_bytes)
                    
                # Convert first page to png
                doc = fitz.open(temp_pdf_path)
                page = doc.load_page(0)
                pix = page.get_pixmap(dpi=300)
                pix.save(temp_image_path)
                doc.close()
                
                # Read converted image bytes
                with open(temp_image_path, "rb") as f:
                    image_bytes = f.read()
            else:
                # Assume it's already an image (png, jpg, etc)
                logger.info(f"Using uploaded image {filename} directly.")
                image_bytes = file_bytes

            logger.info("Sending request to Ollama qwen2.5vl:3b...")
            response = ollama.chat(
                model="qwen2.5vl:3b",
                messages=[
                    {
                        "role": "user",
                        "content": QWEN_OCR_PROMPT,
                        "images": [image_bytes]
                    }
                ],
                options={
                    "num_ctx": 8192
                }
            )
            
            return response['message']['content']
            
        except Exception as e:
            logger.error(f"OCR Error: {str(e)}")
            raise e
            
        finally:
            # Cleanup temporary files
            if os.path.exists(temp_image_path):
                os.remove(temp_image_path)
            if os.path.exists(temp_pdf_path):
                os.remove(temp_pdf_path)
