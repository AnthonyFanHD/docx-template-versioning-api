import os

from langchain_openai import AzureChatOpenAI

BASE_URL = os.getenv('BASE_URL')
API_KEY = os.getenv('API_KEY')
API_VERSION = os.getenv('API_VERSION')
DEPLOYMENT_NAME = os.getenv('DEPLOYMENT_NAME')
MODEL_VERSION = os.getenv('MODEL_VERSION')

chat_model = AzureChatOpenAI(
    azure_endpoint=BASE_URL,
    azure_deployment=DEPLOYMENT_NAME,
    openai_api_version=API_VERSION,
    openai_api_key=API_KEY,
    openai_api_type="azure",
    model_version=MODEL_VERSION,
    temperature=0.8
)
