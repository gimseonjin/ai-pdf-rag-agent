import asyncio
from pathlib import Path
from typing import List
from dotenv import load_dotenv

from pyzerox import zerox
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
import markdown
from bs4 import BeautifulSoup

load_dotenv()

# 전역 임베딩 모델
_embeddings = None

def get_embeddings():
    """임베딩 모델을 싱글톤 패턴으로 반환"""
    global _embeddings
    if _embeddings is None:
        _embeddings = OpenAIEmbeddings(model="text-embedding-3-large")
    return _embeddings


def delete_collection(collection_name: str, persist_directory: str = "./vector_db"):
    """기존 컬렉션 삭제"""
    try:
        embeddings = get_embeddings()
        existing_store = Chroma(
            collection_name=collection_name,
            persist_directory=persist_directory,
            embedding_function=embeddings
        )
        existing_store.delete_collection()
        print(f"컬렉션 '{collection_name}' 삭제 완료")
    except Exception:
        print(f"컬렉션 '{collection_name}'이 존재하지 않거나 삭제 실패")


def pdf_to_vector_db(
    pdf_path: str,
    collection_name: str,
    persist_directory: str = "./vector_db",
    chunk_size: int = 1500,
    chunk_overlap: int = 100,
    model: str = "gpt-4o-mini"
) -> Chroma:
    """
    PDF 파일을 읽어서 vector database에 저장하는 함수
    
    Args:
        pdf_path: PDF 파일 경로
        collection_name: Chroma collection 이름
        persist_directory: vector db 저장 디렉토리
        chunk_size: 텍스트 청킹 크기
        chunk_overlap: 텍스트 청킹 오버랩
        model: OCR에 사용할 모델 (기본값: gpt-4o-mini)
    
    Returns:
        Chroma: 생성된 vector store 객체
    """
    # 디렉토리 생성
    output_dir = Path(persist_directory) / "documents"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    async def process_pdf():
        # PDF를 OCR로 마크다운 변환
        result = await zerox(
            file_path=pdf_path,
            model=model,
            output_dir=str(output_dir),
            select_pages=None
        )
        return result
    
    # OCR 실행
    asyncio.run(process_pdf())
    
    # 실제 생성된 마크다운 파일 찾기
    md_files = list(output_dir.glob("*.md"))
    if not md_files:
        raise FileNotFoundError(f"OCR 처리 후 마크다운 파일을 찾을 수 없습니다: {output_dir}")
    
    # 가장 최근에 생성된 마크다운 파일 사용
    markdown_path = max(md_files, key=lambda x: x.stat().st_mtime)
    pdf_filename = markdown_path.stem
    text_path = output_dir / f"{pdf_filename}.txt"
    
    # 마크다운을 텍스트로 변환
    with open(markdown_path, 'r', encoding='utf-8') as md_file:
        md_content = md_file.read()
    
    html_content = markdown.markdown(md_content)
    soup = BeautifulSoup(html_content, 'html.parser')
    text_content = soup.get_text()
    
    with open(text_path, 'w', encoding='utf-8') as txt_file:
        txt_file.write(text_content)
    
    # 텍스트 분할
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=['\n\n', '\n']
    )
    
    # 문서 로드 및 분할
    loader = TextLoader(str(text_path))
    document_list = loader.load_and_split(text_splitter)
    
    # 임베딩 모델 가져오기
    embeddings = get_embeddings()
    
    # 컬렉션에 문서 추가 (기존 컬렉션이 있으면 추가, 없으면 새로 생성)
    try:
        existing_store = Chroma(
            collection_name=collection_name,
            persist_directory=persist_directory,
            embedding_function=embeddings
        )
        existing_store.add_documents(document_list)
        vector_store = existing_store
    except Exception:
        # 컬렉션이 존재하지 않으면 새로 생성
        vector_store = Chroma.from_documents(
            documents=document_list,
            embedding=embeddings,
            collection_name=collection_name,
            persist_directory=persist_directory
        )
    
    return vector_store


def search_vector_db(
    query: str,
    collection_name: str,
    persist_directory: str = "./vector_db",
    k: int = 4
) -> List[Document]:
    """
    Vector database에서 검색하는 함수
    
    Args:
        query: 검색 쿼리
        collection_name: Chroma collection 이름
        persist_directory: vector db 디렉토리
        k: 반환할 문서 개수
    
    Returns:
        List[Document]: 검색된 문서 리스트
    """
    # 임베딩 모델 가져오기
    embeddings = get_embeddings()
    
    # 기존 vector store 로드
    vector_store = Chroma(
        collection_name=collection_name,
        persist_directory=persist_directory,
        embedding_function=embeddings
    )
    
    # 검색 실행
    retriever = vector_store.as_retriever(search_kwargs={"k": k})
    results = retriever.invoke(query)

    return results