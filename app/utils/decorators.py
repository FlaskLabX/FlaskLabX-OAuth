"""
装饰器工具
==========

提供常用的装饰器，简化路由保护和参数验证。
"""

from functools import wraps
from flask import request, session, g
from app.core.auth import AuthManager
from app.utils.responses import unauthorized_response, error_response


def login_required(f):
    """
    登录验证装饰器
    
    使用方式：
        @app.route('/protected')
        @login_required
        def protected_route():
            user = g.current_user
            return {'user_id': user.id}
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        
        if not user_id:
            return unauthorized_response('请先登录')
        
        user = AuthManager.get_user_by_id(user_id)
        if not user:
            session.clear()
            return unauthorized_response('用户不存在')
        
        if not user.is_active:
            return unauthorized_response('账户已被禁用')
        
        # 将用户对象存储到 g 对象中
        g.current_user = user
        
        return f(*args, **kwargs)
    
    return decorated_function


def validate_json(*required_fields):
    """
    JSON 数据验证装饰器
    
    使用方式：
        @app.route('/api/register', methods=['POST'])
        @validate_json('email', 'password')
        def register():
            data = request.get_json()
            # data 中保证有 email 和 password 字段
    
    Args:
        *required_fields: 必需的字段名
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not request.is_json:
                from app.utils.responses import validation_error_response
                return validation_error_response({'_error': 'Content-Type 必须是 application/json'})
            
            data = request.get_json()
            if not data:
                from app.utils.responses import validation_error_response
                return validation_error_response({'_error': '请求体不能为空'})
            
            # 验证必需字段
            errors = {}
            for field in required_fields:
                if field not in data or not data[field]:
                    errors[field] = f'{field} 字段是必需的'
            
            if errors:
                from app.utils.responses import validation_error_response
                return validation_error_response(errors)
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def guest_only(f):
    """
    仅游客访问装饰器（已登录用户不能访问）
    
    使用方式：
        @app.route('/login')
        @guest_only
        def login():
            # 只有未登录用户才能访问
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        
        if user_id:
            user = AuthManager.get_user_by_id(user_id)
            if user and user.is_active:
                return error_response('您已登录', code=400)
        
        return f(*args, **kwargs)
    
    return decorated_function
