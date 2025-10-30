# 📄 PDF RAG Agent
LangChain과 LangGraph를 활용한 PDF 문서 질의응답 시스템

## 주요 기능
이 프로젝트는 PDF 문서에 대해 자연어로 질문하고 답변을 받을 수 있는 RAG(Retrieval-Augmented Generation) 시스템입니다:

**다중 PDF 지원**: 여러 개의 PDF 파일을 동시에 처리하고 통합 검색

**벡터 검색**: OpenAI text-embedding-3-large 모델을 사용한 문서 검색

**대화형 인터페이스**: Streamlit 기반 웹 UI로 채팅 형태의 질의응답

### 벡터 스토어 설정
- **컬렉션명**: pdf_rag_collection (자동 설정)
- **임베딩 모델**: OpenAI text-embedding-3-large
- **저장 위치**: `./vector_db`
- **검색 방식**: 유사도 기반 벡터 검색

### RAG 에이전트 구조
- **LangGraph 워크플로우**: 단일 RAG 노드 구성
- **검색 도구**: 벡터 DB 검색 기능
- **시스템 프롬프트**: 한국어 응답 최적화
- **오류 처리**: 관련 정보 부족 시 적절한 안내

## 📁 프로젝트 구조
```
pdf-rag-agent/
├── .env                    # 환경 변수 (OpenAI API 키)
├── README.md               # 프로젝트 설명
├── app.py                  # Streamlit 웹 애플리케이션
├── pdf_rag_agent.py        # RAG 에이전트 핵심 로직
├── pdf_rag_utils.py        # PDF 처리 및 벡터DB 유틸리티
├── pyproject.toml          # 프로젝트 설정
├── notebook/               # Jupyter 노트북 실험
└── vector_db/              # Chroma 벡터 데이터베이스
```

## How to run

### 1. 필수 요구사항
- Python 3.8 이상
- OpenAI API Key
- uv 패키지 관리자

### 2. 환경 설정
프로젝트 루트에 `.env` 파일을 생성하고 다음 내용을 추가하세요:

```
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. 가상환경 활성화 및 의존성 설치
```bash
# 가상환경 활성화
source .venv/bin/activate

# Streamlit 웹 애플리케이션 실행
streamlit run app.py
```

#### 4. 웹 브라우저에서 `http://localhost:8501` 접속 시:
![데모](imageg/image.png)
- 📁 사이드바: PDF 업로드 및 처리
- 💬 메인 영역: 채팅 인터페이스
- ✨ 실시간 응답: PDF 내용 기반 답변

## How to use

### 1. PDF 파일 업로드
- 웹 인터페이스의 사이드바에서 PDF 파일 선택
- 여러 개의 PDF 파일 동시 업로드 가능

### 2. PDF 처리
- "📊 PDF 처리 시작" 버튼 클릭
- 자동으로 벡터 임베딩 생성 및 Chroma DB 저장

### 3. 질의응답
- 처리 완료 후 채팅 인터페이스에서 자연어 질문
- PDF 내용 기반 실시간 답변 생성

### 4. 대화 관리
- 대화 내역 자동 저장
- "🗑️ 대화 내역 초기화" 버튼으로 초기화 가능


## 🔧 핵심 모듈

### app.py
- Streamlit 웹 애플리케이션 메인 파일
- PDF 업로드 및 처리 인터페이스
- 채팅 기반 질의응답 UI

### pdf_rag_agent.py
- RAG 에이전트 핵심 로직
- LangGraph 워크플로우 구성
- 질의응답 처리 함수

### pdf_rag_utils.py  
- PDF 문서 처리 유틸리티
- 벡터 데이터베이스 관리
- 문서 임베딩 및 저장 기능

## 🛠️ 기술 스택
- **LangChain**: AI 애플리케이션 개발 프레임워크
- **LangGraph**: 그래프 기반 에이전트 워크플로우 관리
- **OpenAI GPT-4o**: 고성능 언어 모델
- **Chroma**: 벡터 데이터베이스
- **Streamlit**: 웹 애플리케이션 인터페이스
- **uv**: Python 패키지 관리 도구