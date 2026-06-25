from FlagEmbedding import FlagReranker
from pathlib import Path
from app.conf.reranker_config import reranker_config
from app.core.logger import logger

_reranker_model = None

def _resolve_reranker_model_name() -> str:
    configured_model = (reranker_config.bge_reranker_large or "").strip()
    if configured_model and Path(configured_model).exists():
        return configured_model
    if configured_model:
        logger.warning(
            f"BGE_RERANKER_LARGE does not exist: {configured_model}. "
            "Falling back to BAAI/bge-reranker-large."
        )
    return "BAAI/bge-reranker-large"

def get_reranker_model():
    global _reranker_model  
    if _reranker_model is None:
        _reranker_model= FlagReranker(
            model_name_or_path=_resolve_reranker_model_name(),
            device=reranker_config.bge_reranker_device or "cpu",
            use_fp16=reranker_config.bge_reranker_fp16
        )
    return _reranker_model
