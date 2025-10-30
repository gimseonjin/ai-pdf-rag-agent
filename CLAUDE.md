# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a PDF RAG (Retrieval-Augmented Generation) agent built with Python. The project allows users to query PDF documents using natural language through a conversational AI interface powered by LangChain and LangGraph.

## Architecture

- **Core Framework**: LangChain with LangGraph for agent orchestration
- **Vector Store**: Chroma for document embeddings and similarity search
- **LLM**: OpenAI GPT-4o for chat completion
- **Embeddings**: OpenAI text-embedding-3-large model
- **Development Environment**: Jupyter notebooks for experimentation and development

## Project Structure

- `notebook/` - Contains Jupyter notebooks for development and experimentation
  - `pdf-rag-agent.ipynb` - Main notebook with RAG agent implementation
  - `pdf-rag.ipynb` - Additional RAG experiments
  - `Cursor-Invoice-Sample.pdf` - Sample PDF for testing
  - `cursor_invoice_sample_collection/` - Chroma vector store collection
- `pdf/` - Directory for PDF documents (currently empty)
- `.env` - Environment variables (contains OpenAI API key)

## Development Commands

This project uses `uv` for Python package management:

```bash
# Activate virtual environment
source .venv/bin/activate

# Install dependencies using uv
uv pip install [package-name]

# Start Jupyter notebook server
jupyter notebook
```

## Key Dependencies

- `langgraph` - Graph-based agent framework
- `langchain` - LLM application framework  
- `langchain-openai` - OpenAI integration
- `langchain-chroma` - Chroma vector store integration
- `pydantic` - Data validation

## Environment Setup

The project requires an OpenAI API key set in `.env`:
```
OPENAI_API_KEY=your-key-here
```

## Vector Store Configuration

The RAG system uses Chroma with:
- Collection name: "cursor_invoice_sample_collection"
- Persist directory: "./cursor_invoice_sample_collection" 
- Embedding function: OpenAI text-embedding-3-large
- Retriever: k=3 for top 3 similar documents

## Agent Implementation

The RAG agent includes:
- Vector store search tool for document retrieval
- Korean language system prompt for responses
- LangGraph workflow with single RAG node
- Error handling for missing or irrelevant information