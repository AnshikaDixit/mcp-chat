import json
from openai import OpenAI

class OllamaService:
    def __init__(self, base_url: str, model: str):
        self.client = OpenAI(base_url=base_url, api_key="ollama")
        self.model = model

    def add_user_message(self, messages: list, message):
        if isinstance(message, list):
            # If it's a list of tool results, we need to append them individually as 'tool' role messages in OpenAI format
            for msg in message:
                messages.append(msg)
        else:
            messages.append({"role": "user", "content": message})

    def add_assistant_message(self, messages: list, message):
        # OpenAI message object to dict
        msg_dict = {"role": "assistant", "content": message.content}
        if message.tool_calls:
            msg_dict["tool_calls"] = [
                {
                    "id": t.id,
                    "type": "function",
                    "function": {
                        "name": t.function.name,
                        "arguments": t.function.arguments,
                    }
                } for t in message.tool_calls
            ]
        messages.append(msg_dict)

    def text_from_message(self, message):
        return message.content or ""

    def chat(
        self,
        messages,
        system=None,
        temperature=1.0,
        tools=None,
    ):
        # convert system prompt
        api_messages = []
        if system:
            api_messages.append({"role": "system", "content": system})
        api_messages.extend(messages)

        params = {
            "model": self.model,
            "messages": api_messages,
            "temperature": temperature,
        }

        if tools:
            # Convert tools to OpenAI format
            openai_tools = []
            for t in tools:
                openai_tools.append({
                    "type": "function",
                    "function": {
                        "name": t["name"],
                        "description": t["description"],
                        "parameters": t["input_schema"]
                    }
                })
            params["tools"] = openai_tools

        response = self.client.chat.completions.create(**params)
        return response.choices[0].message
