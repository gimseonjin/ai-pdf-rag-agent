import streamlit as st
import tempfile
import os
from pathlib import Path
from pdf_rag_utils import pdf_to_vector_db, delete_collection
from pdf_rag_agent import setup_rag_agent, query as rag_query

# 페이지 설정
st.set_page_config(
    page_title="PDF RAG Agent",
    page_icon="📄",
    layout="wide"
)

# 세션 상태 초기화
if "agent" not in st.session_state:
    st.session_state.agent = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pdfs_processed" not in st.session_state:
    st.session_state.pdfs_processed = False

# 메인 타이틀
st.title("📄 PDF RAG Agent")
st.markdown("PDF 파일들을 업로드하고 내용에 대해 질문해보세요!")

# 사이드바 - PDF 업로드 섹션
with st.sidebar:
    st.header("📁 PDF 업로드")
    
    # 컬렉션 이름 고정
    collection_name = "pdf_rag_collection"
    
    # PDF 파일 업로드 (여러 파일 가능)
    uploaded_files = st.file_uploader(
        "PDF 파일 선택",
        type="pdf",
        accept_multiple_files=True,
        help="여러 개의 PDF 파일을 선택할 수 있습니다"
    )
    
    # 업로드된 파일 목록 표시
    if uploaded_files:
        st.write(f"**업로드된 파일 ({len(uploaded_files)}개):**")
        for file in uploaded_files:
            st.write(f"- {file.name}")
    
    # PDF 처리 버튼
    if uploaded_files and st.button("📊 PDF 처리 시작", type="primary"):
        with st.spinner("PDF 파일들을 처리하고 벡터 DB에 저장 중..."):
            try:
                # 기존 컬렉션 삭제
                st.write("🗑️ 기존 컬렉션 삭제 중...")
                delete_collection(collection_name, "./vector_db")
                
                # 임시 디렉토리 생성
                with tempfile.TemporaryDirectory() as temp_dir:
                    # 각 PDF 파일 처리
                    for i, uploaded_file in enumerate(uploaded_files):
                        # 임시 파일로 저장
                        temp_file_path = os.path.join(temp_dir, uploaded_file.name)
                        with open(temp_file_path, "wb") as f:
                            f.write(uploaded_file.read())
                        
                        st.write(f"📄 처리 중: {uploaded_file.name} ({i+1}/{len(uploaded_files)})")
                        
                        # PDF를 벡터 DB에 저장 (기존 컬렉션에 추가)
                        pdf_to_vector_db(
                            pdf_path=temp_file_path,
                            collection_name=collection_name,
                            persist_directory="./vector_db"
                        )
                
                # RAG 에이전트 설정
                setup_rag_agent(
                    collection_name=collection_name,
                    persist_directory="./vector_db"
                )
                st.session_state.pdfs_processed = True
                
                st.success(f"✅ {len(uploaded_files)}개의 PDF 파일이 성공적으로 처리되었습니다!")
                st.balloons()
                
            except Exception as e:
                st.error(f"❌ 처리 중 오류가 발생했습니다: {str(e)}")
    
    # 처리 상태 표시
    if st.session_state.pdfs_processed:
        st.success("✅ PDF 처리 완료! 아래에서 질문해보세요.")
    else:
        st.info("PDF 파일을 업로드하고 처리를 시작하세요.")

# 메인 영역 - 채팅 인터페이스
if st.session_state.pdfs_processed:
    st.header("💬 PDF 내용에 대해 질문하기")
    
    # 기존 대화 내역 표시
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # 새로운 질문 입력
    if prompt := st.chat_input("PDF 내용에 대해 질문해보세요..."):
        # 사용자 메시지 추가
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # AI 응답 생성
        with st.spinner("답변 생성 중..."):
            try:
                response = rag_query(prompt)
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                error_msg = f"죄송합니다. 오류가 발생했습니다: {str(e)}"
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
        
        # 페이지 새로고침하여 메시지 표시
        st.rerun()
    
    # 대화 내역 초기화 버튼
    if st.session_state.messages:
        if st.button("🗑️ 대화 내역 초기화"):
            st.session_state.messages = []
            st.rerun()

else:
    # PDF가 처리되지 않았을 때 안내 메시지
    st.info("👈 먼저 사이드바에서 PDF 파일을 업로드하고 처리해주세요.")
    
    # 사용 방법 안내
    st.markdown("""
    ## 📋 사용 방법
    
    1. **사이드바에서 PDF 업로드**: 하나 또는 여러 개의 PDF 파일을 선택하세요
    2. **컬렉션 이름 설정**: PDF들이 저장될 컬렉션 이름을 지정하세요  
    3. **PDF 처리 시작**: 업로드된 PDF들을 벡터 데이터베이스에 저장합니다
    4. **질문하기**: 처리가 완료되면 PDF 내용에 대해 자유롭게 질문하세요
    
    ## ✨ 특징
    
    - 🔄 **다중 PDF 지원**: 여러 개의 PDF 파일을 한 번에 처리
    - 🧠 **RAG 기술**: 벡터 검색과 생성형 AI 결합
    - 💬 **대화형 인터페이스**: 자연스러운 채팅 형태로 질문
    - 🔍 **정확한 답변**: PDF 내용을 기반으로 한 신뢰할 수 있는 답변
    """)

# 푸터
st.markdown("---")
st.markdown("💡 **Tips**: 구체적이고 명확한 질문을 하면 더 정확한 답변을 받을 수 있습니다!")