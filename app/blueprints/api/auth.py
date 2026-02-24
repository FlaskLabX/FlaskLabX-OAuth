"""
认证 API
========

提供用户注册、登录、登出等认证相关的 API。

端点：
- POST /api/auth/register - 注册
- POST /api/auth/login - 登录
- POST /api/auth/logout - 登出
- GET  /api/auth/me - 获取当前用户信息
- PUT  /api/auth/password - 修改密码
"""

from flask import request, session, g
from app.blueprints.api import api_bp
from app.core.auth import AuthManager
from app.utils import (
    success_response,
    error_response,
    login_required,
    validate_json,
    guest_only
)


@api_bp.route('/auth/register', methods=['POST'])
@guest_only
@validate_json('email', 'password')
def register():
    """
    用户注册
    
    请求体：
    {
        "email": "user@example.com",
        "password": "password123",
        "username": "username"  // 可选
    }
    
    响应：
    {
        "success": true,
        "data": {
            "user": {...},
            "message": "注册成功"
        },
        "message": "注册成功",
        "code": 201
    }
    """
    data = request.get_json()
    
    email = data['email']
    password = data['password']
    username = data.get('username')
    
    # 注册用户
    user, error = AuthManager.register(email, password, username)
    
    if error:
        return error_response(error)
    
    # 自动登录
    session['user_id'] = user.id
    session.permanent = True
    
    return success_response(
        data={'user': user.to_dict()},
        message='注册成功',
        code=201
    )


@api_bp.route('/auth/login', methods=['POST'])
@guest_only
@validate_json('email', 'password')
def login():
    """
    用户登录
    
    请求体：
    {
        "email": "user@example.com",
        "password": "password123",
        "remember": true  // 可选，是否记住登录
    }
    
    响应：
    {
        "success": true,
        "data": {
            "user": {...}
        },
        "message": "登录成功",
        "code": 200
    }
    """
    data = request.get_json()
    
    email = data['email']
    password = data['password']
    remember = data.get('remember', False)
    
    # 验证用户
    user, error = AuthManager.authenticate(email, password)
    
    if error:
        return error_response(error, code=401)
    
    # 设置 session
    session['user_id'] = user.id
    session.permanent = remember
    
    return success_response(
        data={'user': user.to_dict()},
        message='登录成功'
    )


@api_bp.route('/auth/logout', methods=['POST'])
@login_required
def logout():
    """
    用户登出
    
    响应：
    {
        "success": true,
        "data": null,
        "message": "登出成功",
        "code": 200
    }
    """
    session.clear()
    
    return success_response(message='登出成功')


@api_bp.route('/auth/me', methods=['GET'])
@login_required
def get_current_user():
    """
    获取当前登录用户信息
    
    响应：
    {
        "success": true,
        "data": {
            "user": {...}
        },
        "message": "获取成功",
        "code": 200
    }
    """
    user = g.current_user
    
    return success_response(
        data={'user': user.to_dict(include_sensitive=True)},
        message='获取成功'
    )


@api_bp.route('/auth/password', methods=['PUT'])
@login_required
@validate_json('old_password', 'new_password')
def update_password():
    """
    修改密码
    
    请求体：
    {
        "old_password": "old123",
        "new_password": "new123"
    }
    
    响应：
    {
        "success": true,
        "data": null,
        "message": "密码修改成功",
        "code": 200
    }
    """
    user = g.current_user
    data = request.get_json()
    
    old_password = data['old_password']
    new_password = data['new_password']
    
    # 更新密码
    success, error = AuthManager.update_password(user, old_password, new_password)
    
    if not success:
        return error_response(error)
    
    return success_response(message='密码修改成功')
