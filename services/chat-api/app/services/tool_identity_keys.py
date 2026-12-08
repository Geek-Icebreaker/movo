# >>> CUSTOM:agent-platform-identity >>>
"""
身份令牌签名密钥加载（智能体平台 → 业务中台）。

私钥只允许通过环境变量或挂载文件提供，**绝不放进工具 config**：
`external_tools` 会把整个 config 打进日志（`external_tools.py` 的 logger.info）。

私钥来源优先级：
    1. TOOL_IDENTITY_JWT_PRIVATE_KEY_FILE      指向 PEM 文件
    2. TOOL_IDENTITY_JWT_PRIVATE_KEY           PEM 内联（支持 \n 转义）
    3. /run/askai-secrets/tool-identity-jwt.pem  （容器内默认挂载点，零配置）

全局开关 TOOL_IDENTITY_JWT_ENABLED：
    未设置 → 允许，由每个工具的 config.identityInjection.enabled 决定
    0/false → 强制关闭，任何工具都不注入
"""
from __future__ import annotations

import os
from functools import lru_cache

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

DEFAULT_ISSUER = "agent-platform"
DEFAULT_KID = "ap-2026-01"
DEFAULT_AUDIENCE = "django-agent-gateway"

DEFAULT_KEY_FILE = "/run/askai-secrets/tool-identity-jwt.pem"

_FALSE_VALUES = {"0", "false", "no", "off"}


class IdentityKeyError(RuntimeError):
    """签名密钥不可用"""


def identity_enabled() -> bool:
    """全局开关：只有显式关闭时才返回 False"""
    raw = os.getenv("TOOL_IDENTITY_JWT_ENABLED", "").strip().lower()
    if not raw:
        return True
    return raw not in _FALSE_VALUES


def _read_pem() -> str:
    path = os.getenv("TOOL_IDENTITY_JWT_PRIVATE_KEY_FILE", "").strip()
    if path:
        try:
            with open(path, "r", encoding="utf-8") as handle:
                return handle.read().strip()
        except OSError as exc:
            raise IdentityKeyError(f"读取身份私钥文件失败：{path}") from exc

    inline = os.getenv("TOOL_IDENTITY_JWT_PRIVATE_KEY", "").strip()
    if inline:
        return inline.replace("\\n", "\n")

    if os.path.exists(DEFAULT_KEY_FILE):
        try:
            with open(DEFAULT_KEY_FILE, "r", encoding="utf-8") as handle:
                return handle.read().strip()
        except OSError as exc:
            raise IdentityKeyError(f"读取默认身份私钥失败：{DEFAULT_KEY_FILE}") from exc
    return ""


@lru_cache(maxsize=1)
def _load_signing_key():
    pem = _read_pem()
    if not pem:
        raise IdentityKeyError(
            "未配置身份令牌私钥：请设置 TOOL_IDENTITY_JWT_PRIVATE_KEY_FILE / "
            "TOOL_IDENTITY_JWT_PRIVATE_KEY，或把 PEM 放到 {}".format(DEFAULT_KEY_FILE)
        )
    try:
        key = serialization.load_pem_private_key(pem.encode("utf-8"), password=None)
    except (ValueError, TypeError) as exc:
        raise IdentityKeyError("身份令牌私钥格式不正确（需要 PEM PKCS#8 私钥）") from exc
    if not isinstance(key, rsa.RSAPrivateKey):
        raise IdentityKeyError("身份令牌私钥必须是 RSA（RS256）")
    return key


def get_signing_key():
    return _load_signing_key()


def get_kid() -> str:
    return os.getenv("TOOL_IDENTITY_JWT_KID", "").strip() or DEFAULT_KID


def get_issuer() -> str:
    return os.getenv("TOOL_IDENTITY_JWT_ISSUER", "").strip() or DEFAULT_ISSUER


def reset_cache() -> None:
    """测试用：清空密钥缓存，让下次调用重新读取环境变量"""
    _load_signing_key.cache_clear()


# <<< CUSTOM:agent-platform-identity <<<
