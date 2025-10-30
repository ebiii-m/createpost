from copy import deepcopy  # تغییر به deepcopy برای دیکشنری‌ها

class BaseData:
    """Base class for managing SEO-related data and prompts."""
    
    def __init__(self) -> None:
        """Initialize BaseData with default values."""
        self.__base_body: dict = {
            'url': '',
            'headers': {
                'Authorization': 'Bearer ',
                'content-type': 'application/json'
            },
            'data': {
                'model': "openai/gpt-4o-mini",
                'messages': [
                    {
                        'role': 'user',
                        'content': [
                            {
                                'type': 'text',
                                'text': ''
                            }
                        ]
                    }
                ]
            }
        }

        self.__base_response: dict = {
            'status': '',
            'content': {
                'h1': '',
                'meta-desc': '',
                'title': '',
                'sections': [],
                'base_section': {
                    'h2': '',
                    'text': ''
                }
            }
        }
        self.__base_prompt: list = [
            "Hi, I want to write a post for my website in ",
            ". Please provide 8 SEO-optimized keywords for a website post in ",
            ' Respond in JSON format with a "keywords" key containing a list of strings: '
        ]
        self.__lang: str = ""
        self.__heading_prompt: str = """
            Please provide 8 SEO-optimized headings for this title and keywords. Respond in JSON format with a "headings" key containing a list of strings: 
        """
        self.__h1: str = ""
        self.__title: str = ""
        self.__section_prompt: str = """
            Please provide a 300-word text (max 300 words) with SEO optimization for this heading and title. Respond in JSON format with a "content" key containing a string: 
        """
        self.__meta_desc_prompt: str = """
            Please provide a meta description with max 160 characters and SEO optimization for this title. Respond in JSON format with a "meta" key containing a string: 
        """
        self.__title_prompt: str = """
            Please provide a meta title with SEO optimization for this title. Respond in JSON format with a "title" key containing a string:  
        """
        self.__h1_prompt: str = """
            Please provide an H1 heading with SEO optimization, min 50 and max 60 characters, for this title. Respond in JSON format with an "h1" key containing a string: 
        """

    @property
    def base_body(self) -> dict | None:
        """Return a deep copy of base_body."""
        return deepcopy(self.__base_body)
    
    @base_body.setter
    def base_body(self, value: dict) -> None:
        """Set base_body with validation."""
        if not isinstance(value, dict):
            raise ValueError("base_body must be a dictionary")
        self.__base_body = value
    
    @property
    def base_response(self) -> dict | None:
        """Return a deep copy of base_response."""
        return deepcopy(self.__base_response)
    
    @base_response.setter
    def base_response(self, value: dict) -> None:
        """Set base_response with validation."""
        if not isinstance(value, dict):
            raise ValueError("base_response must be a dictionary")
        self.__base_response = value
    
    @property
    def base_prompt(self) -> list | None:
        """Return base_prompt."""
        return self.__base_prompt.copy()
    
    @base_prompt.setter
    def base_prompt(self, value: list) -> None:
        """Set base_prompt with validation."""
        if not isinstance(value, list):
            raise ValueError("base_prompt must be a list")
        self.__base_prompt = value
    
    @property
    def lang(self) -> str | None:
        """Return lang."""
        return self.__lang
    
    @lang.setter
    def lang(self, value: str) -> None:
        """Set lang with validation."""
        if not isinstance(value, str):
            raise ValueError("lang must be a string")
        self.__lang = value
    
    @property
    def heading_prompt(self) -> str | None:
        """Return heading_prompt."""
        return self.__heading_prompt
    
    @heading_prompt.setter
    def heading_prompt(self, value: str) -> None:
        """Set heading_prompt with validation."""
        if not isinstance(value, str):
            raise ValueError("heading_prompt must be a string")
        self.__heading_prompt = value
    
    @property
    def h1(self) -> str | None:
        """Return h1."""
        return self.__h1
    
    @h1.setter
    def h1(self, value: str) -> None:
        """Set h1 with validation."""
        if not isinstance(value, str):
            raise ValueError("h1 must be a string")
        self.__h1 = value
    
    @property
    def title(self) -> str | None:
        """Return title."""
        return self.__title
    
    @title.setter
    def title(self, value: str) -> None:
        """Set title with validation."""
        if not isinstance(value, str):
            raise ValueError("title must be a string")
        self.__title = value
    
    @property
    def section_prompt(self) -> str | None:
        """Return section_prompt."""
        return self.__section_prompt
    
    @section_prompt.setter
    def section_prompt(self, value: str) -> None:
        """Set section_prompt with validation."""
        if not isinstance(value, str):
            raise ValueError("section_prompt must be a string")
        self.__section_prompt = value
    
    @property
    def meta_desc_prompt(self) -> str | None:
        """Return meta_desc_prompt."""
        return self.__meta_desc_prompt
    
    @meta_desc_prompt.setter
    def meta_desc_prompt(self, value: str) -> None:
        """Set meta_desc_prompt with validation."""
        if not isinstance(value, str):
            raise ValueError("meta_desc_prompt must be a string")
        self.__meta_desc_prompt = value
    
    @property
    def title_prompt(self) -> str | None:
        """Return title_prompt."""
        return self.__title_prompt
    
    @title_prompt.setter
    def title_prompt(self, value: str) -> None:
        """Set title_prompt with validation."""
        if not isinstance(value, str):
            raise ValueError("title_prompt must be a string")
        self.__title_prompt = value
    
    @property
    def h1_prompt(self) -> str | None:
        """Return h1_prompt."""
        return self.__h1_prompt
    
    @h1_prompt.setter
    def h1_prompt(self, value: str) -> None:
        """Set h1_prompt with validation."""
        if not isinstance(value, str):
            raise ValueError("h1_prompt must be a string")
        self.__h1_prompt = value
