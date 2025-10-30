from typing import Literal, List
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from langchain_core.documents import Document
from langgraph.graph import START, END, MessagesState, StateGraph
from langgraph.types import Command
from langchain.agents import create_agent
from langchain.tools import tool

from pdf_rag_utils import search_vector_db

load_dotenv()

# 전역 변수
# llm
_llm = None
# graph
_graph = None
# collection name
_current_collection = None
# persist directory
_current_persist_dir = None

def get_llm():
    """LLM 모델을 싱글톤 패턴으로 반환"""
    global _llm
    if _llm is None:
        _llm = ChatOpenAI(model="gpt-4o")
    return _llm

def create_rag_graph(collection_name: str, persist_directory: str = "./vector_db"):
    """RAG 그래프 생성"""
    
    @tool
    def search_vector_store(query: str) -> List[Document]:
        """vector store에서 검색하는 도구"""
        return search_vector_db(
            query=query,
            collection_name=collection_name,
            persist_directory=persist_directory
        )
    
    # RAG 에이전트 생성
    rag_agent = create_agent(
        model=get_llm(),
        tools=[search_vector_store],
        system_prompt="""넌 PDF RAG 에이전트야. vector store에서 받아온 정보가 질문에 도움이 될 수 있는지 판단해.
만약 도움이 된다면 그 정보를 바탕으로 질문에 대답해.
만약 도움이 되지 않는다면 질문을 다시 생각해보라고 말해.
답변은 한국어로 해줘."""
    )
    
    def rag_agent_node(state: MessagesState) -> Command[Literal[END]]:
        answer = rag_agent.invoke(state)
        last_message = answer['messages'][-1].content
        return Command(
            goto=END,
            update={'messages': [HumanMessage(content=last_message, name='rag_agent')]}
        )
    
    # 그래프 빌더 생성
    graph_builder = StateGraph(MessagesState)
    graph_builder.add_node('rag_agent_node', rag_agent_node)
    graph_builder.add_edge(START, 'rag_agent_node')
    graph_builder.add_edge('rag_agent_node', END)
    
    return graph_builder.compile()

def setup_rag_agent(collection_name: str, persist_directory: str = "./vector_db"):
    """RAG 에이전트 설정"""
    global _graph, _current_collection, _current_persist_dir
    _current_collection = collection_name
    _current_persist_dir = persist_directory
    _graph = create_rag_graph(collection_name, persist_directory)

def query(question: str) -> str:
    """질문을 받아 답변을 반환"""
    if _graph is None:
        raise ValueError("먼저 setup_rag_agent()를 호출해서 에이전트를 설정해주세요.")
    
    result = _graph.invoke({
        "messages": [HumanMessage(content=question)]
    })
    
    return result['messages'][-1].content