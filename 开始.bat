@echo off
chcp 65001 > nul
setlocal

:: =================================================================
:: Minecraft AI 助手 - 一键启动脚本
:: =================================================================

:: --- 配置 ---
set VENV_DIR=.\venv
set OLLAMA_MODEL=phi3:3.8b-mini-instruct-q3_K_S
set KNOWLEDGE_BASE_DIR=my_mc_knowledge_base
set DB_DIR=mc_local_db

title Minecraft AI 助手启动程序

echo.
echo  ================================================
echo.
echo      欢迎使用 Minecraft AI 助手启动器！
echo.
echo  ================================================
echo.

:: --- 1. 检查 Python 环境 ---
echo [1/5] 正在检查 Python 环境...
python --version > nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo  [错误] 未在系统中找到 Python！
    echo  请先从 python.org 下载并安装 Python 3.8 或更高版本。
    echo  安装时请务必勾选 "Add Python to PATH"。
    echo.
    pause
    exit /b
)
echo  Python 环境已找到！
echo.

:: --- 2. 创建并激活虚拟环境 ---
echo [2/5] 正在准备本地 Python 虚拟环境...
if not exist "%VENV_DIR%\Scripts\activate.bat" (
    echo  首次运行，正在创建新的虚拟环境...
    python -m venv %VENV_DIR%
    if %errorlevel% neq 0 (
        echo.
        echo  [错误] 创建虚拟环境失败！请检查 Python 安装。
        echo.
        pause
        exit /b
    )
    echo  虚拟环境创建成功！
)
call "%VENV_DIR%\Scripts\activate.bat"
echo  虚拟环境已激活。
echo.

:: --- 3. 安装依赖 ---
echo [3/5] 正在检查并安装依赖库 (如果需要)...
pip install -r requirements.txt --log pip_install.log
if %errorlevel% neq 0 (
    echo.
    echo  [错误] 依赖库安装失败！请查看 pip_install.log 获取详细信息。
    echo  常见问题：torch 安装失败。请尝试手动安装适合您 CUDA 版本的 torch。
    echo.
    pause
    exit /b
)
echo  所有依赖库均已准备就绪！
echo.

:: --- 4. 检查 Ollama 模型和知识库 ---
echo [4/5] 正在检查 Ollama 模型和知识库状态...

:: 检查 Ollama 模型是否下载
echo  请确保您已通过 Ollama 下载了模型: %OLLAMA_MODEL%
echo  下载命令: ollama pull %OLLAMA_MODEL%
echo.

:: 检查知识库是否构建
if not exist "%DB_DIR%" (
    echo  [注意] 检测到知识库未构建！
    echo  请将您的 Minecraft 代码和文档放入 "%KNOWLEDGE_BASE_DIR%" 目录。
    echo  即将运行知识库构建程序 (main_build_db.py)...
    echo  此过程将读取所有文件并创建向量数据库，可能需要较长时间。
    echo.
    pause
    python main_build_db.py
    if %errorlevel% neq 0 (
        echo.
        echo  [错误] 知识库构建失败！请检查 main_build_db.py 的输出。
        echo.
        pause
        exit /b
    )
    echo.
    echo  知识库构建完成！
) else (
    echo  知识库 "%DB_DIR%" 已存在。
)
echo.

:: --- 5. 启动 FastAPI 服务 ---
echo [5/5] 启动 AI 服务...
echo.
echo  ================================================
echo.
echo      请确保 Ollama 正在后台运行！
echo      服务将启动在 http://127.0.0.1:8000
echo.
echo  ================================================
echo.
pause

:: 启动 uvicorn 服务器
:: 使用 set OLLAMA_MODEL=%OLLAMA_MODEL% 来将模型名称传递给 api_server.py
set OLLAMA_MODEL=%OLLAMA_MODEL%
uvicorn api_server:app --host 0.0.0.0 --port 8000 --reload

echo.
echo  服务已停止。感谢使用！
echo.
pause
endlocal
