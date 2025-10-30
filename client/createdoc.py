from docx import Document
import os

class DocxGenerator:
    def __init__(self, output_path: str, filename: str):
        self.document = Document()
        self.output_path = output_path
        self.filename = filename
    
    def generate_from_api_response(self, api_response: dict) -> bool:
        """
        ایجاد سند ساده از پاسخ API
        
        Args:
            api_response: دیکشنری حاوی پاسخ API
            
        Returns:
            bool: True اگر موفق باشد
        """
        try:
            content = api_response.get('content', {})
            
            # عنوان اصلی
            if 'title' in content:
                self.document.add_heading(content['title'], level=0)
            
            # توضیحات متا
            if 'meta-desc' in content:
                self.document.add_paragraph(content['meta-desc'])
            
            # عنوان H1
            if 'h1' in content:
                self.document.add_heading(content['h1'], level=1)
            
            # پردازش بخش‌ها
            for section in content.get('sections', []):
                if 'h2' in section:
                    self.document.add_heading(section['h2'], level=2)
                if 'text' in section:
                    self.document.add_paragraph(section['text'])
            
            return True
        except Exception as e:
            print(f"Error generating document: {e}")
            return False
    
    def save(self) -> str:
        """
        ذخیره سند Word
        
        Returns:
            str: مسیر کامل فایل ذخیره شده یا None در صورت خطا
        """
        try:
            os.makedirs(self.output_path, exist_ok=True)
            full_path = os.path.join(self.output_path, f"{self.filename}.docx")
            self.document.save(full_path)
            return full_path
        except Exception as e:
            print(f"Error saving document: {e}")
            return None