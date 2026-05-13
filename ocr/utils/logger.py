#-*- coding:utf-8 -*-

import logging,os
import logging.handlers
from pathlib import Path


class LoggerManager:
    _initialized = False

    @classmethod
    def init(
        cls,
        base_dir: Path,
        level: int = logging.INFO,
        log_name: str = "app.log",
        when: str = "midnight",   # 时间切割
        interval: int = 1,
        backup_count: int = 7,
        max_bytes: int = None,    # 如果设置 -> 使用大小切割
    ):
        """
        初始化日志系统（只会执行一次）

        :param base_dir: 基础目录
        :param level: 日志级别
        :param log_name: 日志文件名
        :param when: 时间切割单位 (S/M/H/D/midnight)
        :param interval: 间隔
        :param backup_count: 保留文件数量
        :param max_bytes: 文件大小切割（bytes），优先生效
        """
        if cls._initialized:
            return

        log_dir = os.path.join(base_dir, "logs")
        if not os.path.isdir(log_dir):
            os.makedirs(log_dir)

        logger = logging.getLogger()
        logger.setLevel(level)

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(filename)s:%(lineno)d | %(message)s"
        )

        # ===== 控制台 =====
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # ===== 文件 =====
        log_file = os.path.join(log_dir, log_name)

        if max_bytes:
            # 按大小切割
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding="utf-8",
            )
        else:
            # 按时间切割（默认）
            file_handler = logging.handlers.TimedRotatingFileHandler(
                log_file,
                when=when,
                interval=interval,
                backupCount=backup_count,
                encoding="utf-8",
            )

        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        cls._initialized = True

    @staticmethod
    def get_logger(name: str = None) -> logging.Logger:
        """
        获取 logger
        """
        return logging.getLogger(name)