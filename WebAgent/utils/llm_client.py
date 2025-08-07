import os
from google import genai
from PIL import Image
from dotenv import load_dotenv
from google.genai import types
import getpass
import logging
import asyncio
from typing import Optional

load_dotenv()

def get_values(name:str):
    if os.getenv(name):
        return os.getenv(name)
    else:
        return getpass.getpass(f"Enter {name}: ")


MODEL_NAME = get_values("MODEL_NAME")
MULTI_MODAL_MODEL_NAME = get_values("MULTI_MODAL_MODEL_NAME")
GEMINI_API_KEY = get_values("GEMINI_API_KEY")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler())


class GeminiLLMClient:
    def __init__(self):

        self.client = genai.Client(
            api_key=GEMINI_API_KEY,
            http_options=types.HttpOptions(api_version='v1alpha')
        )
        logger.info("GeminiLLMClient initialized.")

    async def generate_response(self, prompt: str, model: str = MODEL_NAME) -> str:
        """
        Generates text content using a specified Gemini model asynchronously.

        Args:
            prompt (str): The input prompt for the LLM.
            model (str, optional): The model to use for generation. Defaults to MODEL_NAME.

        Returns:
            str: The generated text content.
            
        """
    
        logger.info(f"LLM Client: Calling {model} with prompt (first 100 chars): {prompt[:100]}...")

        try:
            contents = types.Content(
                role='user',
                parts=[types.Part.from_text(text=prompt)]
            )
            response = await self.client.aio.models.generate_content(
                model=model,
                contents=contents
            )

            return response.text
        except Exception as e:
            logger.error(f"Error calling Gemini {model} for text generation: {e}")
            raise

    async def generate_multimodal_response(self, prompt: str, image_path: Optional[str] = None, model: str = MULTI_MODAL_MODEL_NAME) -> str:
        """
        Generates content using a specified Gemini multimodal model asynchronously

        Args:
            prompt (str): The input prompt for the LLM.
            image_path (Optional[str], optional): The path to the image to be used for multimodal generation. Defaults to None.
            model (str, optional): The model to use for generation. Defaults to MULTI_MODAL_MODEL_NAME.

        Returns:
            str: The generated content.

        """
        logger.info(f"LLM Client: Calling {model} with prompt (first 100 chars): {prompt[:100]}... and image: {image_path}")
        try:
            contents = types.Content(
                role='user',
                parts=[types.Part.from_text(text=prompt)]
            )
            if image_path:
                img = types.Part.from_uri(uri=image_path)
            response = await self.client.aio.models.generate_content(
                model=model,
                contents=[contents, img] if image_path else contents    
            )

            return response.text
        except Exception as e:
            logger.error(f"Error calling Gemini {model} for multimodal generation: {e}")
            raise

gemini_llm_client = GeminiLLMClient()

if __name__ == "__main__":
    results = asyncio.run(gemini_llm_client.generate_multimodal_response("""
                                                    Context:
                                                    Alice puts a cookie in a red box. Bob moves it to a blue box while Alice is away.
                                                    Question:
                                                    Where will Alice look for the cookie?
                                                """))
    print("================\nResults: ",results)

