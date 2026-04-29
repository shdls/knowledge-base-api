from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from dotenv import load_dotenv
from supabase import create_client
import os

load_dotenv()

app = FastAPI(title="Knowledge Base API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Supabase connection
supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_KEY")
)

# Data Model
class Item(BaseModel):
    title: str
    content: str
    url: Optional[str] = None
    tags: List[str] = []
    type: str = "found"

# Routes
@app.get("/")
def root():
    return {"message": "Knowledge Base API running"}

@app.get("/items")
def get_items():
    response = supabase.table("knowledge_items").select("*").order("created_at", desc=True).execute()
    return response.data

@app.post("/items")
def create_item(item: Item):
    response = supabase.table("knowledge_items").insert(item.dict()).execute()
    return response.data[0]

@app.get("/items/search/{query}")
def search_items(query: str):
    response = supabase.table("knowledge_items").select("*").ilike("title", f"%{query}%").execute()
    return response.data

@app.get("/items/{item_id}")
def get_item(item_id: str):
    response = supabase.table("knowledge_items").select("*").eq("id", item_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Item not found")
    return response.data[0]

@app.delete("/items/{item_id}")
def delete_item(item_id: str):
    supabase.table("knowledge_items").delete().eq("id", item_id).execute()
    return {"message": "Deleted"}