#-*- coding:utf-8 -*-
import os
import re
import sys
from pathlib import Path
import yaml


ENV_VALUE_PATTERN = re.compile(r"^\$\{([A-Za-z_][A-Za-z0-9_]*)(?::([^}]*))?\}$")


def get_path(*paths):
    base_dir = Path(sys.argv[0]).resolve().parent
    if os.getenv("GS_BASE_DIR"):
        base_dir = Path(os.getenv("GS_BASE_DIR")).resolve()
    return os.path.join(base_dir, *paths)

def _resolve_env_values(value):
    if isinstance(value, dict):
        return {key: _resolve_env_values(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_resolve_env_values(item) for item in value]
    if isinstance(value, str):
        # 支持 ${ENV} 和 ${ENV:default} 两种写法，方便配置和密钥分离。
        match = ENV_VALUE_PATTERN.fullmatch(value)
        if not match:
            return value

        env_name, default = match.groups()
        env_value = os.getenv(env_name)
        if env_value is not None:
            return env_value
        if default is not None:
            return default
        raise RuntimeError("缺少必需的环境变量:%s" % env_name)
    return value

def load_yaml(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    # 统一在加载配置后解析环境变量占位符，业务层无需再关心来源。
    return _resolve_env_values(data)
