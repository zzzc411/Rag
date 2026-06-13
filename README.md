# 掌柜智库 RAG

掌柜智库 RAG 是一个面向产品资料、设备手册和业务文档的知识库问答项目。项目提供文档导入、文档解析、向量化入库、多路检索、重排和答案生成能力，适合构建企业内部资料检索、售前/售后知识助手、设备说明书问答等场景。

## 核心能力

- 文档导入：支持通过 Web 页面或接口上传 PDF、Markdown 等资料。
- 文档解析：使用 MinerU / magic-pdf 将 PDF 转换为 Markdown，并处理文档图片。
- 文档切分：将长文档拆分为适合检索和模型处理的文本块。
- 向量入库：使用 BGE-M3 生成 embedding，并写入 Milvus。
- 实体/产品识别：从文档和问题中识别产品名称、型号等业务实体。
- 多路检索：支持普通向量检索、HyDE 向量检索、知识图谱检索和 Web Search MCP 检索。
- 结果融合与重排：使用 RRF 和 reranker 对候选内容重新排序。
- 问答生成：基于检索结果调用 OpenAI 兼容接口生成答案。
- 会话能力：使用 MongoDB 保存查询历史，支持会话历史读取与清理。

## 技术栈

- Python 3.11+
- FastAPI / Uvicorn
- LangGraph / LangChain
- Milvus / pymilvus
- BGE-M3 / BGE Reranker
- MinerU / magic-pdf
- MongoDB
- MinIO
- Neo4j
- OpenAI 兼容模型接口

## 项目结构

```text
app/
  clients/                 # Milvus、MinIO、MongoDB、Neo4j 客户端
  conf/                    # 环境变量配置读取
  core/                    # 日志、prompt 加载等基础能力
  import_process/          # 文档导入流程
    agent/                 # LangGraph 导入工作流
    api/                   # 文件上传与任务状态接口
    page/                  # 导入页面
  query_process/           # 查询问答流程
    agent/                 # LangGraph 查询工作流
    api/                   # 问答、SSE、历史接口
    page/                  # 聊天页面
  lm/                      # LLM、embedding、reranker 调用封装
  tool/                    # 模型下载工具
  utils/                   # 路径、任务状态、SSE、格式化等工具
doc/                       # 示例/测试知识库文档
prompts/                   # 问答、改写、识别等 prompt 模板
test/                      # 测试与调试脚本
```

## 环境准备

1. 安装依赖管理工具 `uv`。
2. 准备外部服务：Milvus、MongoDB、MinIO、Neo4j。
3. 准备模型：BGE-M3、BGE Reranker，以及可用的 OpenAI 兼容大模型接口。
4. 复制示例配置：

```bash
cp .env.example .env
```

5. 修改 `.env` 中的服务地址、模型路径和 API Key。

安装 Python 依赖：

```bash
uv sync
```

## 启动服务

文档导入服务默认运行在 `127.0.0.1:8000`：

```bash
uv run python -m app.import_process.api.file_import_service
```

打开导入页面：

```text
http://127.0.0.1:8000/import.html
```

查询问答服务默认运行在 `127.0.0.1:8001`：

```bash
uv run python -m app.query_process.api.query_service
```

打开聊天页面：

```text
http://127.0.0.1:8001/chat.html
```

## 主要接口

导入服务：

- `POST /upload`：上传一个或多个文档，并触发后台导入流程。
- `GET /status/{task_id}`：查询导入任务状态和已完成节点。
- `GET /import.html`：导入页面。

查询服务：

- `GET /health`：健康检查。
- `POST /query`：提交问题，支持同步或流式处理。
- `GET /stream/{session_id}`：通过 SSE 获取流式结果。
- `GET /history/{session_id}`：读取会话历史。
- `DELETE /history/{session_id}`：清理会话历史。
- `GET /chat.html`：聊天页面。

## 导入流程

```text
node_entry
  -> node_pdf_to_md / node_md_img
  -> node_document_split
  -> node_item_name_recognition
  -> node_bge_embedding
  -> node_import_milvus
```

## 查询流程

```text
node_item_name_confirm
  -> 多路检索
    -> node_search_embedding
    -> node_search_embedding_hyde
    -> node_web_search_mcp
    -> node_query_kg
  -> node_rrf
  -> node_rerank
  -> node_answer_output
```

## 配置说明

项目使用 `.env` 管理运行配置，常用配置包括：

- `OPENAI_API_KEY` / `OPENAI_BASE_URL`：OpenAI 兼容模型接口。
- `BGE_M3_PATH` / `BGE_DEVICE` / `BGE_FP16`：embedding 模型配置。
- `BGE_RERANKER_LARGE` / `BGE_RERANKER_DEVICE`：reranker 模型配置。
- `MILVUS_URL` / `CHUNKS_COLLECTION` / `ITEM_NAME_COLLECTION`：Milvus 配置。
- `MONGO_URL` / `MONGO_DB_NAME`：MongoDB 会话历史配置。
- `MINIO_ENDPOINT` / `MINIO_BUCKET_NAME`：MinIO 文件存储配置。
- `NEO4J_URI` / `NEO4J_USERNAME` / `NEO4J_PASSWORD`：知识图谱配置。
- `MINERU_API_TOKEN` / `MINERU_BASE_URL`：MinerU 文档解析配置。

不要提交真实 `.env`、日志、运行输出、缓存和本地模型文件。仓库已经通过 `.gitignore` 忽略这些内容。

## 仓库说明

`doc/` 中保留了用于测试和演示的文档语料。较大的本地压缩包和运行产物不会进入 Git，以避免仓库体积过大和泄露本地环境数据。
