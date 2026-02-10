"""
MinIO Object Storage Client
MinIO 对象存储客户端：用于存储和检索分析结果和媒体文件
"""

import logging
from pathlib import Path
from typing import Optional, List, Tuple

from minio import Minio
from minio.error import S3Error

logger = logging.getLogger(__name__)


class MinIOClient:
    """
    MinIO S3-compatible object storage client.
    MinIO S3 兼容的对象存储客户端
    """

    def __init__(
        self,
        endpoint: str = "localhost:9000",
        access_key: str = "minioadmin",
        secret_key: str = "minioadmin",
        secure: bool = False,
    ) -> None:
        """
        Initialize MinIO client.
        初始化 MinIO 客户端

        Args:
            endpoint: MinIO endpoint URL / MinIO 端点 URL
            access_key: Access key / 访问密钥
            secret_key: Secret key / 秘密密钥
            secure: Use HTTPS / 使用 HTTPS
        """
        self.endpoint = endpoint
        self.access_key = access_key
        self.secret_key = secret_key
        self.secure = secure

        self.client = Minio(
            endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure,
        )
        logger.info(f"MinIO client initialized: {endpoint}")

    def create_bucket_if_not_exists(self, bucket_name: str) -> bool:
        """
        Create bucket if it doesn't exist.
        如果存储桶不存在则创建

        Args:
            bucket_name: Name of the bucket / 存储桶名称

        Returns:
            True if created or exists / 如果已创建或存在返回 True
        """
        try:
            if not self.client.bucket_exists(bucket_name):
                self.client.make_bucket(bucket_name)
                logger.info(f"Bucket created: {bucket_name}")
            return True
        except S3Error as e:
            logger.error(f"Error creating bucket {bucket_name}: {e}")
            return False

    def upload_file(
        self,
        bucket_name: str,
        file_path: str,
        object_name: Optional[str] = None,
        content_type: str = "application/octet-stream",
    ) -> bool:
        """
        Upload file to MinIO bucket.
        上传文件到 MinIO 存储桶

        Args:
            bucket_name: Target bucket name / 目标存储桶名称
            file_path: Local file path / 本地文件路径
            object_name: Object name in bucket (default: filename) / 存储桶中的对象名
            content_type: MIME type / MIME 类型

        Returns:
            True if successful / 是否成功
        """
        try:
            self.create_bucket_if_not_exists(bucket_name)

            file_path_obj = Path(file_path)
            if not file_path_obj.exists():
                logger.error(f"File not found: {file_path}")
                return False

            if object_name is None:
                object_name = file_path_obj.name

            file_size = file_path_obj.stat().st_size

            with open(file_path, "rb") as file_data:
                self.client.put_object(
                    bucket_name,
                    object_name,
                    file_data,
                    file_size,
                    content_type=content_type,
                )

            logger.info(f"File uploaded: {bucket_name}/{object_name}")
            return True
        except S3Error as e:
            logger.error(f"Error uploading file: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error uploading file: {e}")
            return False

    def download_file(
        self,
        bucket_name: str,
        object_name: str,
        file_path: str,
    ) -> bool:
        """
        Download file from MinIO bucket.
        从 MinIO 存储桶下载文件

        Args:
            bucket_name: Source bucket name / 源存储桶名称
            object_name: Object name in bucket / 存储桶中的对象名
            file_path: Local destination path / 本地目标路径

        Returns:
            True if successful / 是否成功
        """
        try:
            response = self.client.get_object(bucket_name, object_name)

            Path(file_path).parent.mkdir(parents=True, exist_ok=True)

            with open(file_path, "wb") as file_data:
                for d in response.stream(32 * 1024):
                    file_data.write(d)

            logger.info(f"File downloaded: {bucket_name}/{object_name} -> {file_path}")
            return True
        except S3Error as e:
            logger.error(f"Error downloading file: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error downloading file: {e}")
            return False

    def list_objects(
        self, bucket_name: str, prefix: str = "", recursive: bool = True
    ) -> List[str]:
        """
        List objects in bucket.
        列出存储桶中的对象

        Args:
            bucket_name: Bucket name / 存储桶名称
            prefix: Object prefix filter / 对象前缀筛选
            recursive: Recursive listing / 递归列表

        Returns:
            List of object names / 对象名称列表
        """
        try:
            objects = self.client.list_objects(
                bucket_name, prefix=prefix, recursive=recursive
            )
            object_names = [obj.object_name for obj in objects]
            logger.info(f"Listed {len(object_names)} objects in {bucket_name}")
            return object_names
        except S3Error as e:
            logger.error(f"Error listing objects: {e}")
            return []

    def delete_object(self, bucket_name: str, object_name: str) -> bool:
        """
        Delete object from bucket.
        从存储桶中删除对象

        Args:
            bucket_name: Bucket name / 存储桶名称
            object_name: Object name to delete / 要删除的对象名

        Returns:
            True if successful / 是否成功
        """
        try:
            self.client.remove_object(bucket_name, object_name)
            logger.info(f"Object deleted: {bucket_name}/{object_name}")
            return True
        except S3Error as e:
            logger.error(f"Error deleting object: {e}")
            return False

    def get_object_url(
        self, bucket_name: str, object_name: str, expires_days: int = 7
    ) -> Optional[str]:
        """
        Generate presigned URL for object.
        为对象生成预签名 URL

        Args:
            bucket_name: Bucket name / 存储桶名称
            object_name: Object name / 对象名
            expires_days: URL expiration in days / URL 过期天数

        Returns:
            Presigned URL or None / 预签名 URL 或 None
        """
        try:
            from datetime import timedelta

            url = self.client.get_presigned_download_url(
                bucket_name,
                object_name,
                expires=timedelta(days=expires_days),
            )
            return url
        except S3Error as e:
            logger.error(f"Error generating presigned URL: {e}")
            return None
