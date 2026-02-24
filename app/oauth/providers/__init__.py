"""
OAuth 提供商插件
================

包含各个 OAuth 提供商的具体实现。

每个提供商都继承自 BaseOAuthProvider，实现统一的接口。

可用的提供商：
- GitHubProvider: GitHub OAuth
- GoogleProvider: Google OAuth
"""

from .base_provider import BaseOAuthProvider
from .github import GitHubProvider
from .google import GoogleProvider

# 提供商注册表
AVAILABLE_PROVIDERS = {
    'github': GitHubProvider,
    'google': GoogleProvider,
}

__all__ = ['BaseOAuthProvider', 'GitHubProvider', 'GoogleProvider', 'AVAILABLE_PROVIDERS']
