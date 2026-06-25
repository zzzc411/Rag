from modelscope.hub.snapshot_download import snapshot_download


model_dir = snapshot_download("BAAI/bge-m3", cache_dir=r"E:\Models")
print(f"Model downloaded to: {model_dir}")
