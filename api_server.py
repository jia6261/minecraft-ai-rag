'''
这是一个 FastAPI 应用，它为我们的 Minecraft RAG 系统提供了一个 API 端点。
它可以被 Chatbox 或其他任何 HTTP 客户端调用。
'''

import os
import sys
from fastapi import FastAPI
from pydantic import BaseModel
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import Ollama
from fastapi.responses import StreamingResponse

# --- 配置 ---
# 为 1660 Ti 和多任务场景优化的模型
# 如果你有更好的显卡，可以换成 'deepseek-coder:6.7b-instruct' 或 'deepseek-llm:7b-chat'
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "phi3:3.8b-mini-instruct-q3_K_S")
EMBEDDING_MODEL_NAME = "BAAI/bge-large-zh-v1.5"
DB_DIR = "mc_local_db"

# --- 1. 初始化 RAG 链 (在程序启动时加载一次) ---
print("="*50)
print("正在初始化 AI 服务...")

# 检查数据库是否存在
if not os.path.exists(DB_DIR):
    print(f"错误: 数据库目录 '{DB_DIR}' 不存在。")
    print("请先运行 main_build_db.py 或通过 开始.bat 自动构建知识库。")
    sys.exit(1)

print(f"--- 正在加载 Embedding 模型: {EMBEDDING_MODEL_NAME}")
try:
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL_NAME, 
        model_kwargs={'device': 'cuda'} 
    )
except Exception as e:
    print(f"加载 Embedding 模型失败 (CUDA): {e}")
    print("正在尝试使用 CPU 加载...")
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL_NAME, 
        model_kwargs={'device': 'cpu'}
    )

print(f"--- 正在从 '{DB_DIR}' 加载向量数据库...")
vectorstore = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)

retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

print(f"--- 正在连接到 Ollama 模型: {OLLAMA_MODEL}...")
llm = Ollama(model=OLLAMA_MODEL)

template = '''
### 指令 ###
你是一个 Minecraft 助手。严格根据下面提供的【背景知识】，简洁地回答【用户问题】。不要使用任何你自己的知识。

### 背景知识 ###
{context}

### 用户问题 ###
{question}

### 回答 ###
'''
prompt = PromptTemplate.from_template(template)

rag_chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

print("✅ AI 服务已准备就绪！")
print("="*50)

# --- 2. 创建 FastAPI 应用 ---
app = FastAPI(
    title="Minecraft AI RAG Service",
    description="一个通过 RAG 与本地 Minecraft 知识库对话的 API",
)

class QueryRequest(BaseModel):
    prompt: str

# --- 3. 创建 API 端点 --- 
@app.post("/api/chat")
def query_rag(request: QueryRequest):
    question = request.prompt
    print(f"收到问题: {question}")
    return StreamingResponse(rag_chain.stream(question), media_type="text/event-stream")

@app.get("/")
def read_root():
    return {"message": "欢迎来到 Minecraft AI RAG 服务！"}
