import socket
from pathlib import Path
from urllib.parse import urlparse

from dotenv import dotenv_values


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = PROJECT_ROOT / ".env"

REQUIRED_GROUPS = {
    "LLM": [
        "OPENAI_API_KEY",
        "OPENAI_BASE_URL",
        "LLM_DEFAULT_MODEL",
        "VL_MODEL",
        "LLM_DEFAULT_TEMPERATURE",
    ],
    "Embedding": ["BGE_M3_PATH", "BGE_M3", "BGE_DEVICE", "BGE_FP16", "EMBEDDING_DIM"],
    "Reranker": ["BGE_RERANKER_LARGE", "BGE_RERANKER_DEVICE", "BGE_RERANKER_FP16"],
    "Milvus": ["MILVUS_URL", "CHUNKS_COLLECTION", "ITEM_NAME_COLLECTION"],
    "MongoDB": ["MONGO_URL", "MONGO_DB_NAME"],
    "MinIO": [
        "MINIO_ENDPOINT",
        "MINIO_ACCESS_KEY",
        "MINIO_SECRET_KEY",
        "MINIO_BUCKET_NAME",
        "MINIO_IMG_DIR",
        "MINIO_SECURE",
    ],
    "MinerU": ["MINERU_API_TOKEN", "MINERU_BASE_URL"],
    "WebSearch MCP": ["MCP_DASHSCOPE_BASE_URL"],
}

OPTIONAL_GROUPS = {
    "Neo4j": ["NEO4J_URI", "NEO4J_USERNAME", "NEO4J_PASSWORD"],
}

SERVICE_DEFAULT_PORTS = {
    "MILVUS_URL": 19530,
    "MONGO_URL": 27017,
    "MINIO_ENDPOINT": 9000,
    "NEO4J_URI": 7687,
}

PLACEHOLDER_MARKERS = ("your_", "placeholder", "xxx", "replace_me", "<", ">")


def _status(value: str | None) -> str:
    if value is None:
        return "MISSING"
    if value.strip() == "":
        return "EMPTY"
    if any(marker in value.lower() for marker in PLACEHOLDER_MARKERS):
        return "PLACEHOLDER"
    return "OK"


def _masked_check(env: dict[str, str | None], groups: dict[str, list[str]]) -> bool:
    all_ok = True
    for group, keys in groups.items():
        print(f"[{group}]")
        for key in keys:
            value = env.get(key)
            status = _status(value)
            all_ok = all_ok and status == "OK"
            suffix = ""
            if key in {"BGE_M3_PATH", "BGE_RERANKER_LARGE"} and value:
                suffix = f" path_exists={Path(value).exists()}"
            print(f"  {key}: {status}{suffix}")
    return all_ok


def _connectivity_check(env: dict[str, str | None]) -> bool:
    print("[Service connectivity]")
    all_ok = True
    for key, default_port in SERVICE_DEFAULT_PORTS.items():
        value = env.get(key)
        if _status(value) != "OK":
            print(f"  {key}: SKIP")
            all_ok = False
            continue

        raw = value if "://" in value else f"dummy://{value}"
        parsed = urlparse(raw)
        host = parsed.hostname
        port = parsed.port or default_port
        try:
            with socket.create_connection((host, port), timeout=2):
                print(f"  {key}: REACHABLE {host}:{port}")
        except OSError as exc:
            all_ok = False
            print(f"  {key}: UNREACHABLE {host}:{port} ({type(exc).__name__})")
    return all_ok


def main() -> int:
    if not ENV_PATH.exists():
        print(f".env not found: {ENV_PATH}")
        return 2

    env = dotenv_values(ENV_PATH)
    required_ok = _masked_check(env, REQUIRED_GROUPS)
    _masked_check(env, OPTIONAL_GROUPS)
    services_ok = _connectivity_check(env)

    print("[Official consoles]")
    print("  DashScope API key: https://bailian.console.aliyun.com/")
    print("  MinerU API token: https://mineru.net/")
    print("  BGE-M3 model: https://www.modelscope.cn/models/BAAI/bge-m3")
    print("  BGE reranker model: https://www.modelscope.cn/models/BAAI/bge-reranker-large")

    return 0 if required_ok and services_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
