# >>> CUSTOM:agent-platform-identity >>>
"""
身份令牌（RS256 JWT）签发。

只依赖 `cryptography`（chat-api 已通过 pdfminer 间接引入），不新增 pyjwt 依赖。
签名结果与 Django 侧 PyJWT 的 RS256 校验完全兼容。

Claims：
    iss  签发方（TOOL_IDENTITY_JWT_ISSUER，默认 agent-platform）
    sub  当前用户 ID（end_users._id）
    aud  接收方（默认 django-agent-gateway）
    iat  签发时间
    exp  过期时间（默认 300 秒，夹在 30~600 之间）
    jti  唯一 ID，供接收方审计/防重放
Header：
    {"alg": "RS256", "typ": "JWT", "kid": "..."}   ← kid 必须带，接收方据此选公钥
"""
from __future__ import annotations

import base64
import json
import time
import uuid
from typing import Any, Dict, Optional

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding

from app.services.tool_identity_keys import (
    DEFAULT_AUDIENCE,
    get_issuer,
    get_kid,
    get_signing_key,
)

MIN_TTL_SECONDS = 30
MAX_TTL_SECONDS = 600
DEFAULT_TTL_SECONDS = 300


class IdentityTokenError(RuntimeError):
    """令牌签发失败"""


def _b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _encode_json(payload: Dict[str, Any]) -> bytes:
    return json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _clamp_ttl(ttl_seconds: Any) -> int:
    try:
        ttl = int(ttl_seconds)
    except (TypeError, ValueError):
        ttl = DEFAULT_TTL_SECONDS
    return max(MIN_TTL_SECONDS, min(ttl, MAX_TTL_SECONDS))


def mint_identity_token(
    *,
    subject: str,
    audience: str = DEFAULT_AUDIENCE,
    ttl_seconds: int = DEFAULT_TTL_SECONDS,
    now: Optional[float] = None,
    extra_claims: Optional[Dict[str, Any]] = None,
) -> str:
    """
    为指定用户签发一个短期身份令牌。

    :param subject: 用户 ID，来自服务端可信上下文（claims.user_id），不接受 LLM 输入
    :param audience: 接收方标识，按工具绑定，避免一个工具拿到通用令牌
    """
    subject = str(subject or "").strip()
    if not subject:
        raise IdentityTokenError("身份令牌缺少 sub")

    issued_at = int(now if now is not None else time.time())
    payload: Dict[str, Any] = {
        "iss": get_issuer(),
        "sub": subject,
        "aud": str(audience or "").strip() or DEFAULT_AUDIENCE,
        "iat": issued_at,
        "exp": issued_at + _clamp_ttl(ttl_seconds),
        "jti": uuid.uuid4().hex,
    }
    # 附加 claim 不允许覆盖核心 claim
    for key, value in (extra_claims or {}).items():
        if key not in payload and value not in (None, ""):
            payload[key] = value

    header = {"alg": "RS256", "typ": "JWT", "kid": get_kid()}

    signing_input = "{}.{}".format(
        _b64url(_encode_json(header)),
        _b64url(_encode_json(payload)),
    )
    try:
        signature = get_signing_key().sign(
            signing_input.encode("ascii"),
            padding.PKCS1v15(),
            hashes.SHA256(),
        )
    except Exception as exc:  # 密钥不可用时给出明确错误，不要静默降级
        raise IdentityTokenError("身份令牌签名失败：{}".format(exc)) from exc

    return "{}.{}".format(signing_input, _b64url(signature))


# <<< CUSTOM:agent-platform-identity <<<
