from modelscope.hub.snapshot_download import snapshot_download


model_dir = snapshot_download("BAAI/bge-reranker-large", cache_dir=r"E:\Models")
print(f"Model downloaded to: {model_dir}")
