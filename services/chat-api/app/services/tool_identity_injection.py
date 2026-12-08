# >>> CUSTOM:agent-platform-identity >>>
"""
按工具注入「当前操作人」身份 Header。

设计约束（与 MCP 分支保持同一套原则）：
    1. 身份来自服务端可信上下文 claims.user_id，**不是** LLM 可编辑的 tool 参数
    2. 注入必须在 config.headers、LLM Header 参数、authType 之后执行（最后合并）
    3. 目标域名必须在工具配置的 allowedHosts 白名单内，否则拒绝注入（fail closed）
    4. 未显式开启的工具一律不注入，避免存量工具突然多出 Authorization/身份头

工具 config 片段：
    "identityInjection": {
        "enabled": true,
        "audience": "django-agent-gateway",
        "ttlSeconds": 300,
        "allowedHosts": ["business.example.com"]
    }
"""
from __future__ import annotations

from typing import Any, Dict, Iterable
from urllib.parse import urlparse

from app.services.tool_identity_jwt import mint_identity_token
from app.services.tool_identity_keys import DEFAULT_AUDIENCE, identity_enabled

IDENTITY_HEADER = "X-AI-User-Token"
ACTION_HEADER = "X-AI-Action-Id"
TENANT_HEADER = "X-AI-Tenant-Id"

_TRUE_VALUES = {"1", "true", "t", "yes", "y", "on"}


class IdentityInjectionError(ValueError):
    """身份注入被拒绝（配置错误或目标域名不受信任）"""


def _as_dict(value: Any) -> Dict[str, Any]:
    return dict(value) if isinstance(value, dict) else {}


def identity_injection_config(tool: Dict[str, Any]) -> Dict[str, Any]:
    return _as_dict(_as_dict(tool.get("config")).get("identityInjection"))


def is_identity_injection_enabled(tool: Dict[str, Any]) -> bool:
    """只有全局允许 + 工具显式开启时才注入"""
    if not identity_enabled():
        return False
    raw = identity_injection_config(tool).get("enabled")
    if isinstance(raw, bool):
        return raw
    return str(raw or "").strip().lower() in _TRUE_VALUES


def _allowed_hosts(raw: Any) -> list[str]:
    if isinstance(raw, str):
        items: Iterable[Any] = raw.split(",")
    elif isinstance(raw, (list, tuple, set)):
        items = raw
    else:
        items = []
    return [str(item or "").strip().lower() for item in items if str(item or "").strip()]


def host_allowed(host: str, allowed: Iterable[str]) -> bool:
    """精确匹配，或 *.example.com 形式的子域匹配"""
    host = str(host or "").strip().lower()
    if not host:
        return False
    for item in allowed:
        pattern = str(item or "").strip().lower()
        if not pattern:
            continue
        if pattern.startswith("*."):
            if host.endswith(pattern[1:]) and host != pattern[2:]:
                return True
        elif host == pattern:
            return True
    return False


def build_identity_headers(
    tool: Dict[str, Any],
    *,
    url: str,
    user_id: str,
    action_id: str = "",
    tenant_id: str = "",
) -> Dict[str, str]:
    """
    返回需要注入的 Header（不修改入参）。未开启或没有操作人时返回空 dict。

    :raises IdentityInjectionError: 已开启但白名单缺失/不匹配，或令牌签发失败
    """
    if not is_identity_injection_enabled(tool):
        return {}

    user_id = str(user_id or "").strip()
    if not user_id:
        # 后台「测试连接」、定时任务等没有操作人的场景：不注入，绝不伪造身份
        return {}

    config = identity_injection_config(tool)
    allowed = _allowed_hosts(config.get("allowedHosts"))
    if not allowed:
        raise IdentityInjectionError(
            "已开启身份注入但未配置 identityInjection.allowedHosts，拒绝发送身份令牌"
        )

    host = (urlparse(str(url or "")).hostname or "").strip().lower()
    if not host_allowed(host, allowed):
        raise IdentityInjectionError(
            "目标域名不在身份注入白名单内：{}（允许：{}）".format(host or "<empty>", ", ".join(allowed))
        )

    audience = str(config.get("audience") or "").strip() or DEFAULT_AUDIENCE
    token = mint_identity_token(
        subject=user_id,
        audience=audience,
        ttl_seconds=config.get("ttlSeconds") or 300,
    )

    headers = {IDENTITY_HEADER: token}
    if str(action_id or "").strip():
        headers[ACTION_HEADER] = str(action_id).strip()[:64]
    if str(tenant_id or "").strip():
        headers[TENANT_HEADER] = str(tenant_id).strip()[:64]
    return headers


# <<< CUSTOM:agent-platform-identity <<<
