"""
核心模块
========

包含应用的核心认证逻辑和数据模型。

这个模块是框架的基础，提供：
- 用户认证管理
- 核心数据模型
- 基础认证功能

模块设计原则：
- 最小化依赖
- 高度解耦
- 易于测试
"""

from .auth import AuthManager
from .models import User

__all__ = ['AuthManager', 'User']
