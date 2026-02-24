"""
API 蓝图
========

提供 RESTful API 接口。

所有 API 返回统一的 JSON 格式：
{
    "success": true/false,
    "data": {},
    "message": "操作成功",
    "code": 200
}
"""

from flask import Blueprint

# 创建 API 蓝图
api_bp = Blueprint('api', __name__, url_prefix='/api')

# 导入路由（避免循环导入）
from . import auth, oauth

__all__ = ['api_bp']
