from flask import Flask, request, jsonify
import requests
import json
from base import BaseData

class App:
    """Flask application for handling SEO-related API requests."""
    
    def __init__(self, host: str, port: int) -> None:
        """Initialize the App with host, port, and API configurations."""
        self.__host, self.__port = host, port
        self.__api_key = "your key"
        self.__api_url = "https://openrouter.ai/api/v1/chat/completions"
        self.__base_body: dict = {}
        self.__base_response: dict = {}
        self._app = Flask(__name__)
        self.__initial()

    def __initial(self):
        """Set up Flask routes."""
        @self._app.route('/test', methods=['GET'])
        def test():
            try:
                res = 2 * 2
                return jsonify({
                    "status": "success",
                    "res": "4"
                })
            except Exception as e:
                return jsonify({
                    "status": "error",
                    "res": str(e)
                }), 500
        
        @self._app.route('/get-response', methods=['POST'])
        def get_response():
            try:
                data = request.get_json()
                if not data or 'query' not in data or 'lang' not in data:
                    return jsonify({"status": "error", "message": "Query is required"}), 400
                response = self.get(data['query'], data['lang'])
                return jsonify(response)
            except Exception as e:
                return jsonify({"status": "error", "message": str(e)}), 500

    def get(self, query: str, lang: str) -> dict:
        """Fetch SEO data for the given query."""
        try:
            self.__prop = BaseData()
            self.__base_body = self.__prop.base_body
            self.__base_response = self.__prop.base_response
            self.__base_body_editor()
            print("starting process...")
            self.__prop.lang = lang
            if not self.__prop.lang:
                raise ValueError("Language must be set in self.__prop.lang")
            
            self.__base_body['data']['messages'][0]['content'][0]['text'] = self.__base_prompt_editor(title=query)
            response = requests.post(
                url=self.__base_body['url'],
                headers=self.__base_body['headers'],
                json=self.__base_body['data']
            )
            print(response.text)
            response.raise_for_status()
            content = response.json()['choices'][0]['message']['content']
            # print(content)
            keywords = json.loads((content.replace('json', '').split('```'))[1])['keywords']
            # print(keywords)
            self.__prop.heading_prompt = self.__heading_prompt_editor(title=query, keywords=keywords)
            # print("heading prompt success")
            heading_res = self.__get_headings()
            # print(f"heading success\n{heading_res}")
            # print(len(heading_res))
            meta_res = self.__get_meta_desc(query)
            # print("meta success")
            h1_res = self.__get_h1(query)
            # print(f"h1 success\n{h1_res}")
            title_res = self.__get_title(query)
            # print(f"title success\n{title_res}")
            section_res = [{
                "h2": i,
                "text": self.__get_section(i)
            } for i in heading_res]
            
            # print("section success")

            response = self.__base_response
            response['status'] = 'success'
            response['content']['h1'] = h1_res
            response['content']['meta-desc'] = meta_res
            response['content']['title'] = title_res
            response['content']['sections'] = section_res
            # print(response)
            return response
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def __base_body_editor(self) -> None:
        """Edit base_body with API URL and authorization."""
        self.__base_body['url'] = self.__api_url
        self.__base_body['headers']['Authorization'] = f"Bearer {self.__api_key}"
    
    def __base_prompt_editor(self, title: str) -> str | None:
        return self.__prop.base_prompt[0] + self.__prop.lang + self.__prop.base_prompt[1] + self.__prop.lang + self.__prop.base_prompt[2] + ": " + title

    def __heading_prompt_editor(self, title: str, keywords: list) -> str:
        """Generate heading prompt with title and keywords."""
        text = self.__prop.heading_prompt + title + "\n"
        for i in keywords:
            text += i + "\n"
        return text + "\n" + f"just give me all of this with {self.__prop.lang} language, don't give me response in other languages"

    def __section_prompt_editor(self, heading: str) -> str:
        """Generate section prompt for a given heading."""
        return self.__prop.section_prompt + "\n" + heading + "\n" + f"give me this with {self.__prop.lang} language"

    def __meta_desc_prompt_editor(self, title: str) -> str:
        """Generate meta description prompt for a given title."""
        return self.__prop.meta_desc_prompt + "\n" + title + "\n" + f"give me this with {self.__prop.lang} language"
    
    def __title_prompt_editor(self, title: str) -> str:
        """Generate title prompt for a given title."""
        return self.__prop.title_prompt + "\n" + title + "\n" + f"give me this with {self.__prop.lang} language"
    
    def __h1_prompt_editor(self, title: str) -> str:
        """Generate H1 prompt for a given title."""
        return self.__prop.h1_prompt + "\n" + title  + "\n" + f"give me this with {self.__prop.lang} language"

    def __get_h1(self, default_title: str) -> str:
        """Fetch H1 heading for the given title."""
        self.__base_body['data']['messages'][0]['content'][0]['text'] = self.__h1_prompt_editor(default_title)
        response = requests.post(
            url=self.__base_body['url'],
            headers=self.__base_body['headers'],
            json=self.__base_body['data']
        )
        response.raise_for_status()
        content = response.json()['choices'][0]['message']['content']
        return json.loads((content.replace('json', '').split('```'))[1])['h1']

    def __get_headings(self) -> list:
        """Fetch headings for the given prompt."""
        self.__base_body['data']['messages'][0]['content'][0]['text'] = self.__prop.heading_prompt
        response = requests.post(
            url=self.__base_body['url'],
            headers=self.__base_body['headers'],
            json=self.__base_body['data']
        )
        response.raise_for_status()
        
        content = response.json()['choices'][0]['message']['content']
        # print((content.replace('json', '').split('```'))[1])
        return json.loads((content.replace('json', '').split('```'))[1])['headings']

    def __get_section(self, heading: str) -> str:
        """Fetch section content for the given heading."""
        self.__base_body['data']['messages'][0]['content'][0]['text'] = self.__section_prompt_editor(heading)
        response = requests.post(
            url=self.__base_body['url'],
            headers=self.__base_body['headers'],
            json=self.__base_body['data']
        )
        response.raise_for_status()
        content = response.json()['choices'][0]['message']['content']
        # print(content)
        return json.loads((content.replace('json', '').split('```'))[1])['content']

    def __get_meta_desc(self, title: str) -> str | None:
        """Fetch meta description for the given title."""
        self.__base_body['data']['messages'][0]['content'][0]['text'] = self.__meta_desc_prompt_editor(title)
        response = requests.post(
            url=self.__base_body['url'],
            headers=self.__base_body['headers'],
            json=self.__base_body['data']
        )
        # print(response.json())
        response.raise_for_status()
        content = response.json()['choices'][0]['message']['content']
        # print(content)
        # print(json.loads((content.replace('json', '').split('```'))[1])['meta_description'])
        return json.loads((content.replace('json', '').split('```'))[1])['meta']

    def __get_title(self, default_title: str) -> str:
        """Fetch meta title for the given title."""
        self.__base_body['data']['messages'][0]['content'][0]['text'] = self.__title_prompt_editor(default_title)
        response = requests.post(
            url=self.__base_body['url'],
            headers=self.__base_body['headers'],
            json=self.__base_body['data']
        )
        response.raise_for_status()
        content = response.json()['choices'][0]['message']['content']
        return json.loads((content.replace('json', '').split('```'))[1])['title']
    
    def run(self) -> None:
        self._app.run(
            host = self.__host,
            port = self.__port
        )


if __name__ == '__main__':
    app = App("127.0.0.1", 8000)
    app.run()
