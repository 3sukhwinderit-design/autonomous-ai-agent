import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

MODEL = os.getenv("MODEL")

# One shared client for the whole project.
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
    timeout=60,       # give up after 60 seconds
    max_retries=1     # don't silently retry for minutes
)
