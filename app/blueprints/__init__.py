"""
蓝图模块
========

包含所有的路由蓝图。

当前只包含 API 蓝图，采用 RESTful 设计。
"""

from .api import api_bp

__all__ = ['api_bp']
