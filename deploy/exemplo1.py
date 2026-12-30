from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.openai import OpenAIChat
from agno.knowledge.reader.pdf_reader import PDFReader
from agno.knowledge.knowledge import Knowledge
from agno.vectordb.chroma import ChromaDb

from fastapi import FastAPI
import uvicorn
import asyncio

import os
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

vector_db = ChromaDb(collection="pdf_agent", path="tmp/chromadb", persistent_client=True)
knowledge = Knowledge(vector_db=vector_db)

knowledge.insert(
    url="https://s3.sa-east-1.amazonaws.com/static.grendene.aatb.com.br/releases/2417_2T25.pdf",
    metadata={
        "source": "Grendene", 
        "type": "pdf",
        "description": "Relatorio Trimestral 2T25"
        },
        skip_if_exists=True,
        reader=PDFReader()
)


db = SqliteDb(session_table="agent_session", db_file="tmp/agent.db")

agent = Agent(
    name= "Agente de PDF",
    model= OpenAIChat(id="gpt-6.1-terra", api_key=os.getenv("OPENAI_API_KEY"), reasoning_effort= "none"),
    db= db,
    knowledge=knowledge,
    add_history_to_context= True,
    search_knowledge=True,
    debug_mode=True,
)

# FastAPI app
app = FastAPI(title="Agente de PDF", description="API para responder perguntas sobre o PDF")

@app.post("/agente_pdf")
def agente_pdf(pergunta: str):
    response = agent.run(pergunta)
    message = response.messages[-1]
    return {"message": message.content}

  
if __name__ == "__main__":
    asyncio.run(knowledge.ainsert(
        url="https://s3.sa-east-1.amazonaws.com/static.grendene.aatb.com.br/releases/2417_2T25.pdf",
        metadata={"source":"Grendene", "type":"pdf", "description":"Relatório Trimestral 2T25"},
        skip_if_exists=True,
        reader=PDFReader()
    ))

    uvicorn.run("exemplo1:app", host="0.0.0.0", port=8000, reload=True)

