
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from pydantic import SecretStr

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model_name = os.getenv("GROQ_MODEL")

if not api_key:
    raise ValueError("GROQ_API_KEY missing in .env")

if not model_name:
    raise ValueError("GROQ_MODEL missing in .env")

prompt = ChatPromptTemplate.from_messages([
    ("human", "{question}")
])

model = ChatGroq(
    api_key=SecretStr(api_key),
    model=model_name,
)

chain = prompt | model | StrOutputParser()

print(chain.invoke({
    "question": "Explain cloud computing in two sentences."
}))
