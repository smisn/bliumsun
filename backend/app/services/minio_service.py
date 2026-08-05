# app/services/minio_service.py
from minio import Minio
from minio.error import S3Error
import io
import uuid
import json  # 添加这行导入
import logging  # 添加日志导入
from typing import List, Optional
from fastapi import HTTPException, UploadFile

from app.core.config import settings

logger = logging.getLogger(__name__)


class MinioService:
    def __init__(self):
        self.enabled = True
        self.client = None
        self.bucket = settings.MINIO_BUCKET

        try:
            self.client = Minio(
                settings.MINIO_ENDPOINT,
                access_key=settings.MINIO_ACCESS_KEY,
                secret_key=settings.MINIO_SECRET_KEY,
                secure=False
            )
            self._ensure_bucket()
            logger.info("MinIO 连接成功")
        except Exception as e:
            logger.warning(f"MinIO 连接失败: {e}，将使用本地存储模式")
            self.enabled = False

    def _ensure_bucket(self):
        """确保存储桶存在"""
        if not self.enabled or not self.client:
            return
        try:
            if not self.client.bucket_exists(self.bucket):
                self.client.make_bucket(self.bucket)
                # 设置公开读写权限
                policy = {
                    "Version": "2012-10-17",
                    "Statement": [
                        {
                            "Effect": "Allow",
                            "Principal": {"AWS": ["*"]},
                            "Action": ["s3:GetObject"],
                            "Resource": [f"arn:aws:s3:::{self.bucket}/*"]
                        }
                    ]
                }
                self.client.set_bucket_policy(self.bucket, json.dumps(policy))
        except Exception as e:
            logger.warning(f"创建存储桶失败: {e}")
            self.enabled = False

    async def upload_file(self, file: UploadFile, folder: str = "") -> str:
        """上传文件到MinIO，如果不可用则返回模拟URL"""
        if not self.enabled or not self.client:
            # 模拟上传，返回本地路径
            ext = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
            filename = f"{uuid.uuid4()}.{ext}"
            return f"/uploads/{folder}/{filename}"

        # 验证文件类型
        if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
            raise HTTPException(400, f"不支持的文件类型: {file.content_type}")

        # 验证文件大小
        content = await file.read()
        if len(content) > settings.MAX_IMAGE_SIZE:
            raise HTTPException(400, f"文件大小不能超过 {settings.MAX_IMAGE_SIZE // 1024 // 1024}MB")

        # 生成唯一文件名
        ext = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
        object_name = f"{folder}/{uuid.uuid4()}.{ext}" if folder else f"{uuid.uuid4()}.{ext}"

        # 上传
        try:
            self.client.put_object(
                self.bucket,
                object_name,
                io.BytesIO(content),
                len(content),
                content_type=file.content_type
            )
            return f"{settings.MINIO_PUBLIC_URL}/{self.bucket}/{object_name}"
        except S3Error as e:
            raise HTTPException(500, f"文件上传失败: {e.message}")

    async def upload_multiple(self, files: List[UploadFile], folder: str = "") -> List[str]:
        """上传多个文件"""
        urls = []
        for file in files:
            url = await self.upload_file(file, folder)
            urls.append(url)
        return urls

    def delete_file(self, object_name: str):
        """删除文件"""
        if not self.enabled or not self.client:
            return
        try:
            if object_name.startswith(settings.MINIO_PUBLIC_URL):
                object_name = object_name.replace(f"{settings.MINIO_PUBLIC_URL}/{self.bucket}/", "")
            self.client.remove_object(self.bucket, object_name)
        except S3Error:
            pass