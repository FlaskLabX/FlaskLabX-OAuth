"""
OAuth API
=========

提供 OAuth 认证相关的 API。

端点：
- GET    /api/oauth/<provider>/login - 发起 OAuth 登录
- GET    /api/oauth/<provider>/callback - OAuth 回调
- POST   /api/oauth/<provider>/connect - 连接 OAuth 账户（需登录）
- DELETE /api/oauth/<provider>/disconnect - 断开 OAuth 连接（需登录）
- GET    /api/oauth/connections - 获取已连接的 OAuth 账户（需登录）
- GET    /api/oauth/providers - 获取可用的 OAuth 提供商列表
"""

import secrets
from flask import request, session, redirect, url_for, g
from app.blueprints.api import api_bp
from app.oauth import OAuthManager
from app.utils import (
    success_response,
    error_response,
    not_found_response,
    login_required
)

# 初始化 OAuth 管理器
oauth_manager = OAuthManager()


@api_bp.route('/oauth/providers', methods=['GET'])
def get_providers():
    """
    获取可用的 OAuth 提供商列表
    
    响应：
    {
        "success": true,
        "data": {
            "providers": ["github", "google"]
        },
        "message": "获取成功",
        "code": 200
    }
    """
    providers = oauth_manager.get_available_providers()
    
    return success_response(
        data={'providers': providers},
        message='获取成功'
    )


@api_bp.route('/oauth/<provider>/login', methods=['GET'])
def oauth_login(provider):
    """
    发起 OAuth 登录
    
    参数：
        provider (str): 提供商名称（github, google 等）
    
    查询参数：
        redirect_to (str): 登录成功后的重定向 URL（可选）
    
    流程：
        1. 生成 state 参数（防 CSRF）
        2. 保存 state 到 session
        3. 重定向到 OAuth 提供商授权页面
    """
    if not oauth_manager.is_provider_available(provider):
        return not_found_response(f'OAuth 提供商 "{provider}" 不可用')
    
    # 生成 state 参数（防 CSRF 攻击）
    state = secrets.token_urlsafe(32)
    session[f'oauth_state_{provider}'] = state
    
    # 保存登录成功后的重定向 URL
    redirect_to = request.args.get('redirect_to')
    if redirect_to:
        session['oauth_redirect_to'] = redirect_to
    
    # 获取提供商
    provider_instance = oauth_manager.get_provider(provider)
    
    # 生成回调 URL
    redirect_uri = url_for('api.oauth_callback', provider=provider, _external=True)
    
    # 生成授权 URL
    authorize_url = provider_instance.get_authorize_url(redirect_uri, state)
    
    return redirect(authorize_url)


@api_bp.route('/oauth/<provider>/callback', methods=['GET'])
def oauth_callback(provider):
    """
    OAuth 回调处理
    
    参数：
        provider (str): 提供商名称
    
    查询参数：
        code (str): 授权码
        state (str): 状态参数
        error (str): 错误信息（如果授权失败）
    
    流程：
        1. 验证 state 参数
        2. 使用授权码获取 access token
        3. 获取用户信息
        4. 创建或登录用户
        5. 重定向到指定页面
    """
    if not oauth_manager.is_provider_available(provider):
        return not_found_response(f'OAuth 提供商 "{provider}" 不可用')
    
    # 检查是否有错误
    error = request.args.get('error')
    if error:
        error_description = request.args.get('error_description', '授权失败')
        return error_response(f'OAuth 授权失败: {error_description}')
    
    # 获取授权码和 state
    code = request.args.get('code')
    state = request.args.get('state')
    
    if not code:
        return error_response('缺少授权码')
    
    # 验证 state（防 CSRF）
    saved_state = session.pop(f'oauth_state_{provider}', None)
    if not saved_state or saved_state != state:
        return error_response('State 参数验证失败', code=403)
    
    # 生成回调 URL
    redirect_uri = url_for('api.oauth_callback', provider=provider, _external=True)
    
    # 认证用户
    user, error = oauth_manager.authenticate(provider, code, redirect_uri)
    
    if error:
        return error_response(error)
    
    # 登录用户
    session['user_id'] = user.id
    session.permanent = True
    
    # 获取重定向 URL
    redirect_to = session.pop('oauth_redirect_to', '/')
    
    return redirect(redirect_to)


@api_bp.route('/oauth/<provider>/connect', methods=['POST'])
@login_required
def oauth_connect(provider):
    """
    连接 OAuth 账户（需要已登录）
    
    参数：
        provider (str): 提供商名称
    
    请求体：
    {
        "code": "authorization_code",
        "redirect_uri": "http://..."
    }
    
    响应：
    {
        "success": true,
        "data": null,
        "message": "连接成功",
        "code": 200
    }
    """
    if not oauth_manager.is_provider_available(provider):
        return not_found_response(f'OAuth 提供商 "{provider}" 不可用')
    
    data = request.get_json()
    if not data or 'code' not in data or 'redirect_uri' not in data:
        return error_response('缺少必需参数')
    
    code = data['code']
    redirect_uri = data['redirect_uri']
    user = g.current_user
    
    # 连接 OAuth 账户
    success, error = oauth_manager.connect_oauth_account(
        user, provider, code, redirect_uri
    )
    
    if not success:
        return error_response(error)
    
    return success_response(message=f'{provider} 账户连接成功')


@api_bp.route('/oauth/<provider>/disconnect', methods=['DELETE'])
@login_required
def oauth_disconnect(provider):
    """
    断开 OAuth 连接
    
    参数：
        provider (str): 提供商名称
    
    响应：
    {
        "success": true,
        "data": null,
        "message": "断开成功",
        "code": 200
    }
    """
    if not oauth_manager.is_provider_available(provider):
        return not_found_response(f'OAuth 提供商 "{provider}" 不可用')
    
    user = g.current_user
    
    # 断开连接
    success, error = oauth_manager.disconnect_oauth_account(user, provider)
    
    if not success:
        return error_response(error)
    
    return success_response(message=f'{provider} 账户已断开')


@api_bp.route('/oauth/connections', methods=['GET'])
@login_required
def get_connections():
    """
    获取当前用户的所有 OAuth 连接
    
    响应：
    {
        "success": true,
        "data": {
            "connections": [
                {
                    "id": 1,
                    "provider": "github",
                    "provider_user_id": "123456",
                    "created_at": "2024-01-01T00:00:00",
                    "is_token_expired": false
                }
            ]
        },
        "message": "获取成功",
        "code": 200
    }
    """
    user = g.current_user
    connections = oauth_manager.get_user_connections(user)
    
    return success_response(
        data={'connections': connections},
        message='获取成功'
    )
