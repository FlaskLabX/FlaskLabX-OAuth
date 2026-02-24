"""
OAuth 模块
==========

提供 OAuth 2.0 认证功能，支持多个第三方提供商。

这个模块采用插件化设计：
- 每个 OAuth 提供商都是独立的插件
- 通过 OAuthManager 统一管理
- 易于添加新的提供商

核心组件：
- OAuthManager: OAuth 管理器
- BaseOAuthProvider: OAuth 提供商基类
- providers: 各个提供商的具体实现
"""

from .manager import OAuthManager
from .providers.base_provider import BaseOAuthProvider

__all__ = ['OAuthManager', 'BaseOAuthProvider']
