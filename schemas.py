from pydantic import BaseModel, Field

class OcrResponse(BaseModel):
    success: bool = Field(default=True, description="Indicates if the OCR operation was successful")
    markdown_content: str = Field(..., description="The extracted markdown content and HTML table")

class ErrorResponse(BaseModel):
    success: bool = Field(default=False, description="Indicates failure")
    error: str = Field(..., description="Error message")
