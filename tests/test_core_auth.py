"""
核心认证测试
============

测试 AuthManager 的功能。
"""

import pytest
from app.core.auth import AuthManager
from app.core.models import User
from app.extensions import db


class TestAuthManager:
    """测试 AuthManager"""
    
    def test_register_success(self, app):
        """测试成功注册"""
        user, error = AuthManager.register(
            email='new@example.com',
            password='password123',
            username='newuser'
        )
        
        assert error is None
        assert user is not None
        assert user.email == 'new@example.com'
        assert user.username == 'newuser'
        assert user.has_password()
        assert user.is_active
    
    def test_register_duplicate_email(self, app, test_user):
        """测试重复邮箱注册"""
        user, error = AuthManager.register(
            email='test@example.com',
            password='password123'
        )
        
        assert user is None
        assert '已被注册' in error
    
    def test_register_invalid_email(self, app):
        """测试无效邮箱"""
        user, error = AuthManager.register(
            email='invalid-email',
            password='password123'
        )
        
        assert user is None
        assert '邮箱格式' in error
    
    def test_register_short_password(self, app):
        """测试密码过短"""
        user, error = AuthManager.register(
            email='new@example.com',
            password='123'
        )
        
        assert user is None
        assert '密码长度' in error
    
    def test_authenticate_success(self, app, test_user):
        """测试成功认证"""
        user, error = AuthManager.authenticate(
            email='test@example.com',
            password='password123'
        )
        
        assert error is None
        assert user is not None
        assert user.id == test_user.id
    
    def test_authenticate_wrong_password(self, app, test_user):
        """测试错误密码"""
        user, error = AuthManager.authenticate(
            email='test@example.com',
            password='wrongpassword'
        )
        
        assert user is None
        assert '密码错误' in error
    
    def test_authenticate_nonexistent_user(self, app):
        """测试不存在的用户"""
        user, error = AuthManager.authenticate(
            email='nonexistent@example.com',
            password='password123'
        )
        
        assert user is None
        assert '密码错误' in error
    
    def test_authenticate_oauth_user(self, app, oauth_user):
        """测试 OAuth 用户尝试密码登录"""
        user, error = AuthManager.authenticate(
            email='oauth@example.com',
            password='password123'
        )
        
        assert user is None
        assert '第三方登录' in error
    
    def test_get_user_by_email(self, app, test_user):
        """测试通过邮箱获取用户"""
        user = AuthManager.get_user_by_email('test@example.com')
        
        assert user is not None
        assert user.id == test_user.id
    
    def test_get_user_by_id(self, app, test_user):
        """测试通过 ID 获取用户"""
        user = AuthManager.get_user_by_id(test_user.id)
        
        assert user is not None
        assert user.email == 'test@example.com'
    
    def test_update_password(self, app, test_user):
        """测试修改密码"""
        success, error = AuthManager.update_password(
            test_user,
            'password123',
            'newpassword123'
        )
        
        assert success
        assert error is None
        assert test_user.verify_password('newpassword123')
    
    def test_update_password_wrong_old(self, app, test_user):
        """测试错误的旧密码"""
        success, error = AuthManager.update_password(
            test_user,
            'wrongpassword',
            'newpassword123'
        )
        
        assert not success
        assert '原密码错误' in error
    
    def test_deactivate_user(self, app, test_user):
        """测试停用用户"""
        success = AuthManager.deactivate_user(test_user)
        
        assert success
        assert not test_user.is_active
    
    def test_activate_user(self, app, test_user):
        """测试激活用户"""
        test_user.is_active = False
        db.session.commit()
        
        success = AuthManager.activate_user(test_user)
        
        assert success
        assert test_user.is_active
