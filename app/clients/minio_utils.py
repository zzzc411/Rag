import json

from minio import Minio

from app.conf.minio_config import minio_config
from app.core.logger import logger


minio_client = None


def _create_minio_client():
    client = Minio(
        endpoint=minio_config.endpoint,
        access_key=minio_config.access_key,
        secret_key=minio_config.secret_key,
        secure=minio_config.minio_secure,
    )
    bucket_name = minio_config.bucket_name

    if not client.bucket_exists(bucket_name):
        logger.info(f"MinIO bucket [{bucket_name}] does not exist, creating it")
        client.make_bucket(bucket_name)
    else:
        logger.info(f"MinIO bucket [{bucket_name}] already exists")

    bucket_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {"AWS": ["*"]},
                "Action": ["s3:GetObject"],
                "Resource": [f"arn:aws:s3:::{bucket_name}/*"],
            }
        ],
    }
    client.set_bucket_policy(bucket_name, json.dumps(bucket_policy))
    logger.info(f"MinIO bucket [{bucket_name}] public read policy configured")
    return client


def get_minio_client():
    global minio_client
    if minio_client is not None:
        return minio_client

    try:
        minio_client = _create_minio_client()
    except Exception as exc:
        logger.error(f"MinIO client initialization failed: {exc}", exc_info=True)
        minio_client = None
    return minio_client


minio_client = get_minio_client()
