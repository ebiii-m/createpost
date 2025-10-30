import requests
from typing import Dict, Optional
from dataclasses import dataclass

@dataclass
class APIResponse:
    success: bool
    data: Optional[Dict]
    error: Optional[str]
    status_code: Optional[int]

class APIClient:
    def __init__(self, base_url: str, timeout: int = 30):
        self.base_url = base_url
        self.timeout = timeout
    
    def get_content(self, query: str, lang: str = "english") -> APIResponse:
        endpoint = f"{self.base_url}/get-response"
        payload = {"query": query, "lang": lang}
        
        try:
            response = requests.post(
                endpoint,
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            return APIResponse(
                success=True,
                data=response.json(),
                error=None,
                status_code=response.status_code
            )
            
        except requests.exceptions.RequestException as e:
            status_code = getattr(e.response, 'status_code', None)
            return APIResponse(
                success=False,
                data=None,
                error=str(e),
                status_code=status_code
            )