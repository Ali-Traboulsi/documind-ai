from pydantic import BaseModel
from typing import Optional


class UploadDetails(BaseModel):
    status: str
    file_resource_name: str
    filename: str


class UploadResponse(BaseModel):
    status: str
    upload_details: Optional[UploadDetails] = None
    source_guide: str = ""
