import httpx
import json
from PySide6.QtCore import QThread, Signal

class ProviderWorker(QThread):
    chunk_received = Signal(str)
    finished = Signal()
    error = Signal(str)

    def __init__(self, provider, model, messages, system_prompt):
        super().__init__()
        self.provider = provider
        self.model = model
        self.messages = messages
        self.system_prompt = system_prompt

    def run(self):
        try:
            self.provider.stream_chat(self.model, self.messages, self.system_prompt, self.chunk_received.emit)
            self.finished.emit()
        except Exception as e:
            self.error.emit(str(e))


class AIProvider:
    def get_models(self):
        raise NotImplementedError

    def stream_chat(self, model, messages, system_prompt, callback):
        raise NotImplementedError


class LMStudioProvider(AIProvider):
    def __init__(self, base_url="http://localhost:1234/v1"):
        self.base_url = base_url
        self.name = "LM Studio"

    def get_models(self):
        try:
            response = httpx.get(f"{self.base_url}/models", timeout=3.0)
            response.raise_for_status()
            data = response.json()
            return [m['id'] for m in data.get('data', [])]
        except Exception as e:
            print(f"LM Studio connection error: {e}")
            return []

    def stream_chat(self, model, messages, system_prompt, callback):
        url = f"{self.base_url}/chat/completions"
        
        formatted_messages = []
        if system_prompt:
            formatted_messages.append({"role": "system", "content": system_prompt})
        formatted_messages.extend(messages)

        payload = {
            "model": model,
            "messages": formatted_messages,
            "stream": True,
            "temperature": 0.7
        }

        with httpx.stream("POST", url, json=payload, timeout=30.0) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if line.startswith("data: ") and line != "data: [DONE]":
                    try:
                        data = json.loads(line[6:])
                        if "choices" in data and len(data["choices"]) > 0:
                            delta = data["choices"][0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                callback(content)
                    except json.JSONDecodeError:
                        continue

import keyring

class OpenRouterProvider(AIProvider):
    def __init__(self, base_url="https://openrouter.ai/api/v1"):
        self.base_url = base_url
        self.name = "OpenRouter"
        self.app_name = "UnseenAI"

    def get_api_key(self):
        return keyring.get_password(self.app_name, "openrouter_api_key")

    def set_api_key(self, api_key):
        keyring.set_password(self.app_name, "openrouter_api_key", api_key)

    def get_models(self):
        api_key = self.get_api_key()
        if not api_key:
            return []
            
        try:
            headers = {"Authorization": f"Bearer {api_key}"}
            response = httpx.get(f"{self.base_url}/models", headers=headers, timeout=5.0)
            response.raise_for_status()
            data = response.json()
            # Return list of model ids
            return [m['id'] for m in data.get('data', [])]
        except Exception as e:
            print(f"OpenRouter connection error: {e}")
            return []

    def stream_chat(self, model, messages, system_prompt, callback):
        api_key = self.get_api_key()
        if not api_key:
            callback("Error: OpenRouter API key not configured. Please add it in Settings.")
            return

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "https://unseenai.local",
            "X-Title": "UnseenAI"
        }
        
        formatted_messages = []
        if system_prompt:
            formatted_messages.append({"role": "system", "content": system_prompt})
        formatted_messages.extend(messages)

        payload = {
            "model": model,
            "messages": formatted_messages,
            "stream": True,
            "temperature": 0.7
        }

        with httpx.stream("POST", url, json=payload, headers=headers, timeout=30.0) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if line.startswith("data: ") and line != "data: [DONE]":
                    try:
                        data = json.loads(line[6:])
                        if "choices" in data and len(data["choices"]) > 0:
                            delta = data["choices"][0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                callback(content)
                    except json.JSONDecodeError:
                        continue
