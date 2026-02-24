"""
统一响应格式
============

提供统一的 API 响应格式，确保前后端接口一致性。

响应格式：
{
    "success": true/false,
    "data": {},
    "message": "操作成功",
    "code": 200
}
"""

from flask import jsonify
from typing import Any, Optional


def success_response(
    data: Any = None,
    message: str = '操作成功',
    code: int = 200
):
    """
    成功响应
    
    Args:
        data: 响应数据
        message (str): 响应消息
        code (int): HTTP 状态码
        
    Returns:
        Response: Flask JSON 响应
    """
    response = {
        'success': True,
        'data': data,
        'message': message,
        'code': code
    }
    return jsonify(response), code


def error_response(
    message: str = '操作失败',
    code: int = 400,
    data: Any = None
):
    """
    错误响应
    
    Args:
        message (str): 错误消息
        code (int): HTTP 状态码
        data: 额外的错误数据
        
    Returns:
        Response: Flask JSON 响应
    """
    response = {
        'success': False,
        'data': data,
        'message': message,
        'code': code
    }
    return jsonify(response), code


def validation_error_response(errors: dict):
    """
    验证错误响应
    
    Args:
        errors (dict): 验证错误字典
        
    Returns:
        Response: Flask JSON 响应
    """
    return error_response(
        message='数据验证失败',
        code=422,
        data={'errors': errors}
    )


def unauthorized_response(message: str = '未授权访问'):
    """
    未授权响应
    
    Args:
        message (str): 错误消息
        
    Returns:
        Response: Flask JSON 响应
    """
    return error_response(message=message, code=401)


def forbidden_response(message: str = '禁止访问'):
    """
    禁止访问响应
    
    Args:
        message (str): 错误消息
        
    Returns:
        Response: Flask JSON 响应
    """
    return error_response(message=message, code=403)


def not_found_response(message: str = '资源不存在'):
    """
    资源不存在响应
    
    Args:
        message (str): 错误消息
        
    Returns:
        Response: Flask JSON 响应
    """
    return error_response(message=message, code=404)


def server_error_response(message: str = '服务器内部错误'):
    """
    服务器错误响应
    
    Args:
        message (str): 错误消息
        
    Returns:
        Response: Flask JSON 响应
    """
    return error_response(message=message, code=500)
