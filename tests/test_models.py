"""
数据模型测试
============

测试 User 和 OAuthConnection 模型。
"""

import pytest
from datetime import datetime
from app.core.models import User, OAuthConnection
from app.extensions import db


class TestUserModel:
    """测试 User 模型"""
    
    def test_create_user(self, app):
        """测试创建用户"""
        user = User(
            email='test@example.com',
            username='testuser'
        )
        db.session.add(user)
        db.session.commit()
        
        assert user.id is not None
        assert user.email == 'test@example.com'
        assert user.username == 'testuser'
        assert user.is_active is True
        assert user.created_at is not None
    
    def test_set_password(self, app):
        """测试设置密码"""
        user = User(email='test@example.com')
        user.set_password('password123')
        
        assert user.password_hash is not None
        assert user.password_hash != 'password123'
        assert user.has_password()
    
    def test_verify_password(self, app):
        """测试验证密码"""
        user = User(email='test@example.com')
        user.set_password('password123')
        
        assert user.verify_password('password123')
        assert not user.verify_password('wrongpassword')
    
    def test_user_without_password(self, app):
        """测试没有密码的用户"""
        user = User(email='test@example.com')
        
        assert not user.has_password()
        assert not user.verify_password('anypassword')
    
    def test_update_last_login(self, app):
        """测试更新最后登录时间"""
        user = User(email='test@example.com')
        db.session.add(user)
        db.session.commit()
        
        assert user.last_login is None
        
        user.update_last_login()
        
        assert user.last_login is not None
        assert isinstance(user.last_login, datetime)
    
    def test_to_dict(self, app):
        """测试转换为字典"""
        user = User(
            email='test@example.com',
            username='testuser'
        )
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        data = user.to_dict()
        
        assert data['id'] == user.id
        assert data['email'] == 'test@example.com'
        assert data['username'] == 'testuser'
        assert data['is_active'] is True
        assert data['has_password'] is True
        assert 'password_hash' not in data


class TestOAuthConnectionModel:
    """测试 OAuthConnection 模型"""
    
    def test_create_connection(self, app, test_user):
        """测试创建 OAuth 连接"""
        connection = OAuthConnection(
            user_id=test_user.id,
            provider='github',
            provider_user_id='123456',
            access_token='test_token'
        )
        db.session.add(connection)
        db.session.commit()
        
        assert connection.id is not None
        assert connection.provider == 'github'
        assert connection.provider_user_id == '123456'
        assert connection.access_token == 'test_token'
    
    def test_token_expiry(self, app, test_user):
        """测试 token 过期检测"""
        from datetime import timedelta
        
        # 未过期的 token
        connection = OAuthConnection(
            user_id=test_user.id,
            provider='github',
            provider_user_id='123456',
            access_token='test_token',
            token_expires_at=datetime.utcnow() + timedelta(hours=1)
        )
        db.session.add(connection)
        db.session.commit()
        
        assert not connection.is_token_expired()
        
        # 已过期的 token
        connection.token_expires_at = datetime.utcnow() - timedelta(hours=1)
        db.session.commit()
        
        assert connection.is_token_expired()
    
    def test_update_token(self, app, test_user):
        """测试更新 token"""
        connection = OAuthConnection(
            user_id=test_user.id,
            provider='github',
            provider_user_id='123456',
            access_token='old_token'
        )
        db.session.add(connection)
        db.session.commit()
        
        connection.update_token('new_token', 'refresh_token')
        
        assert connection.access_token == 'new_token'
        assert connection.refresh_token == 'refresh_token'
    
    def test_to_dict(self, app, test_user):
        """测试转换为字典"""
        connection = OAuthConnection(
            user_id=test_user.id,
            provider='github',
            provider_user_id='123456',
            access_token='test_token'
        )
        db.session.add(connection)
        db.session.commit()
        
        data = connection.to_dict()
        
        assert data['id'] == connection.id
        assert data['provider'] == 'github'
        assert data['provider_user_id'] == '123456'
        assert 'access_token' not in data  # 默认不包含敏感信息
        
        # 包含 token
        data_with_tokens = connection.to_dict(include_tokens=True)
        assert 'access_token' in data_with_tokens
