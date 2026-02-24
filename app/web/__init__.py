"""
Web 演示模块
============

提供简单的前端演示页面，展示如何使用 API。

这个模块是可选的，主要用于：
- 演示 API 功能
- 测试 OAuth 流程
- 提供简单的管理界面
"""

from flask import Blueprint

# 创建 Web 蓝图
web_bp = Blueprint('web', __name__)

# 导入路由
from . import routes

__all__ = ['web_bp']
