import json
import streamlit as st
from groq import Groq


class GroqService:
    def __init__(self):
        api_key = st.secrets["groq"]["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"]
        self.client = Groq(api_key=api_key)
        self.model = st.secrets.get("groq", {}).get(
            "model", "llama-3.3-70b-versatile"
        )

    def _complete(self, messages: list[dict]) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.4,
        )
        return response.choices[0].message.content or "I couldn't generate a response."

    def generate_description(self, bike_name: str, category: str) -> str:
        return self._complete([
            {
                "role": "system",
                "content": (
                    "Write concise, appealing e-commerce descriptions. "
                    "Do not invent battery range, motor power, speed, warranty, "
                    "or other specifications that were not provided."
                ),
            },
            {
                "role": "user",
                "content": f"Create a product description for {bike_name}, category: {category}.",
            },
        ])

    def ask_question(self, question: str, bikes: list) -> str:
        catalogue = [
            {
                "name": bike.name,
                "price": bike.price,
                "quantity": bike.quantity,
                "category": bike.category,
                "description": bike.description,
            }
            for bike in bikes
        ]
        return self._complete([
            {
                "role": "system",
                "content": (
                    "You are a helpful electric-bike catalogue assistant. "
                    "Answer only using the supplied catalogue. Do not invent "
                    "products, prices, stock, or technical specifications. "
                    "If the catalogue does not contain the answer, say so."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Current catalogue JSON:\n{json.dumps(catalogue, ensure_ascii=False)}"
                    f"\n\nCustomer question: {question}"
                ),
            },
        ])
