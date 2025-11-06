import os
import sys
from langchain_community.document_loaders import DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter, Language
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# --- 配置 ---
KNOWLEDGE_BASE_DIR = "my_mc_knowledge_base"
DB_DIR = "mc_local_db"
EMBEDDING_MODEL_NAME = "BAAI/bge-large-zh-v1.5"

def build_knowledge_base():
    """
    加载本地文件，分块，并构建 ChromaDB 向量数据库。
    """
    if not os.path.exists(KNOWLEDGE_BASE_DIR):
        print(f"错误: 知识库目录 '{KNOWLEDGE_BASE_DIR}' 不存在。请将您的 .java, .txt, .md 等文件放入此目录。")
        sys.exit(1)

    # 1. 加载数据
    print(f"--- 1. 正在从目录 '{KNOWLEDGE_BASE_DIR}' 递归加载所有文档...")
    loader = DirectoryLoader(
        KNOWLEDGE_BASE_DIR, 
        glob="**/*", 
        show_progress=True, 
        use_multithreading=True,
    )
    try:
        documents = loader.load()
    except Exception as e:
        print(f"加载文档时发生错误: {e}")
        sys.exit(1)
        
    print(f"成功加载了 {len(documents)} 个文档片段。")

    # 2. 分块 (Chunking)
    print("--- 2. 正在对文档进行分块处理...")
    text_splitter = RecursiveCharacterTextSplitter.from_language(
        language=Language.JAVA, 
        chunk_size=1000, 
        chunk_overlap=100
    )
    texts = text_splitter.split_documents(documents)
    print(f"文档被切分成了 {len(texts)} 个知识块。")

    # 3. 向量化并存入数据库
    print(f"--- 3. 正在加载 Embedding 模型: {EMBEDDING_MODEL_NAME}...")
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL_NAME, 
        model_kwargs={'device': 'cuda'}
    )

    print(f"--- 4. 正在构建 ChromaDB 向量数据库到 '{DB_DIR}'...")
    Chroma.from_documents(
        documents=texts,
        embedding=embeddings,
        persist_directory=DB_DIR
    )

    print("="*50)
    print(f"✅ 知识库构建完成！数据库已保存至 {DB_DIR}")
    print("="*50)

if __name__ == "__main__":
    build_knowledge_base()
