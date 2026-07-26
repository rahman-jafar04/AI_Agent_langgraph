import os
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import settings
from fastapi import HTTPException

def get_llm(temperature: float = 0.7):
    # Defaulting to DeepSeek if key exists, otherwise OpenAI, otherwise Gemini
    if settings.DEEPSEEK_API_KEY:
        return ChatOpenAI(
            model="deepseek-chat",
            temperature=temperature,
            api_key=settings.DEEPSEEK_API_KEY,
            base_url="https://api.deepseek.com/v1"
        )
    elif settings.OPENAI_API_KEY:
        return ChatOpenAI(model="gpt-4o", temperature=temperature, api_key=settings.OPENAI_API_KEY)
    elif settings.GEMINI_API_KEY:
        return ChatGoogleGenerativeAI(model="gemini-3.5-flash", temperature=temperature, google_api_key=settings.GEMINI_API_KEY)
        
    raise HTTPException(status_code=500, detail="No LLM API keys found (DEEPSEEK_API_KEY, OPENAI_API_KEY, or GEMINI_API_KEY). Please set one in the environment.")
