"""Cloud storage connector for S3-compatible backends."""

import os
import boto3
from typing import Optional


class CloudStorage:
    """S3-compatible cloud storage for recordings and snapshots.
    
    Supports AWS S3, MinIO, Wasabi, and other S3-compatible services.
    """
    
    def __init__(self, config: dict):
        self.bucket = config.get("bucket", "oculonx-recordings")
        self.prefix = config.get("prefix", "recordings/")
        self.endpoint_url = config.get("endpoint_url", None)
        
        self.client = boto3.client(
            "s3",
            endpoint_url=self.endpoint_url,
            aws_access_key_id=config.get("access_key", ""),
            aws_secret_access_key=config.get("secret_key", ""),
            region_name=config.get("region", "us-east-1"),
        )
    
    def upload(self, local_path: str, remote_key: str = None) -> str:
        """Upload a file to cloud storage."""
        if remote_key is None:
            remote_key = self.prefix + os.path.basename(local_path)
        
        self.client.upload_file(local_path, self.bucket, remote_key)
        return f"s3://{self.bucket}/{remote_key}"
    
    def download(self, remote_key: str, local_path: str) -> str:
        """Download a file from cloud storage."""
        self.client.download_file(self.bucket, remote_key, local_path)
        return local_path
    
    def list_recordings(self, prefix: str = None, max_keys: int = 100) -> list:
        """List recordings in cloud storage."""
        response = self.client.list_objects_v2(
            Bucket=self.bucket,
            Prefix=prefix or self.prefix,
            MaxKeys=max_keys,
        )
        return [obj["Key"] for obj in response.get("Contents", [])]
    
    def delete(self, remote_key: str):
        """Delete a file from cloud storage."""
        self.client.delete_object(Bucket=self.bucket, Key=remote_key)
