from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ScrapeState(BaseModel):
    url: Optional[str] = None
    user_query: Optional[str] = None
    text_model: str = "granite4:latest"
    ocr_model: str = "deepseek-ocr:latest"
    
    page_title: Optional[str] = None
    page_markdown: Optional[str] = None
    images: List[dict] = Field(default_factory=list)
    
    text_foods: List[dict] = Field(default_factory=list)
    ocr_texts: List[str] = Field(default_factory=list)
    image_foods: List[dict] = Field(default_factory=list)
    merged_foods: List[dict] = Field(default_factory=list)
    
    vectors: List[List[float]] = Field(default_factory=list)
    vector_foods: List[dict] = Field(default_factory=list)
    
    db_results: Dict[str, Any] = Field(default_factory=dict)
    
    user_task: str = ""
    manager_plan: Dict[str, Any] = Field(default_factory=dict)
    query_results: List[dict] = Field(default_factory=list)
    
    logs: List[str] = Field(default_factory=list)
    
    def log(self, msg: str):
        t = datetime.now().strftime("%H:%M:%S")
        line = f"[{t}] {msg}"
        print(line)
        self.logs.append(line)
