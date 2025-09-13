from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv

# Load environment variables (e.g., OPENAI_API_KEY)
load_dotenv()

# Initialize FastAPI app
app = FastAPI()

# Add CORS middleware to allow the frontend to access the backend
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- LangChain RAG Setup ---
# Load data from the CSV file
loader = CSVLoader(file_path="disease_diagnosis.csv")
docs = loader.load()

# Create embeddings and a FAISS vector store
embeddings = OpenAIEmbeddings(api_key=os.getenv("OPENAI_API_KEY"))
vectorstore = FAISS.from_documents(docs, embeddings)
retriever = vectorstore.as_retriever()

# Initialize the ChatOpenAI LLM
llm = ChatOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Define the prompt template for the LLM
prompt = ChatPromptTemplate.from_template("""
Answer the following question based only on the provided context. If the answer is not in the context, say that you don't know.
<context>
{context}
</context>
Question: {input}""")

# Create the RAG chain
document_chain = create_stuff_documents_chain(llm, prompt)
rag_chain = create_retrieval_chain(retriever, document_chain)

# --- FastAPI Endpoints ---

class ChatInput(BaseModel):
    message: str

# Add a basic home route

@app.post("/chat/")
async def chat(chat_input: ChatInput):
    """
    Handles chat messages and returns a response from the RAG model.
    """
    response = rag_chain.invoke({"input": chat_input.message})
    return {"response": response['answer']}

@app.get("/")
async def home():
    return {"message": "Doctor Bot API is running."}