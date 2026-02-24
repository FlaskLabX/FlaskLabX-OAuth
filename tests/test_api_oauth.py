"""
OAuth API 测试
==============

测试 /api/oauth/* 端点。
"""

import pytest
import json


class TestOAuthAPI:
    """测试 OAuth API"""
    
    def test_get_providers(self, client):
        """测试获取可用的 OAuth 提供商"""
        response = client.get('/api/oauth/providers')
        
        data = json.loads(response.data)
        
        assert response.status_code == 200
        assert data['success'] is True
        assert 'providers' in data['data']
        assert isinstance(data['data']['providers'], list)
    
    def test_oauth_login_redirect(self, client):
        """测试 OAuth 登录重定向"""
        response = client.get('/api/oauth/github/login', follow_redirects=False)
        
        # 应该重定向到 GitHub
        assert response.status_code == 302
        assert 'github.com' in response.location
    
    def test_oauth_login_invalid_provider(self, client):
        """测试无效的 OAuth 提供商"""
        response = client.get('/api/oauth/invalid/login')
        
        data = json.loads(response.data)
        
        assert response.status_code == 404
        assert data['success'] is False
    
    def test_get_connections_unauthorized(self, client):
        """测试未登录获取连接"""
        response = client.get('/api/oauth/connections')
        
        data = json.loads(response.data)
        
        assert response.status_code == 401
        assert data['success'] is False
    
    def test_get_connections(self, authenticated_client, oauth_user):
        """测试获取 OAuth 连接"""
        # 使用 oauth_user 的 session
        with authenticated_client.session_transaction() as sess:
            sess['user_id'] = oauth_user.id
        
        response = authenticated_client.get('/api/oauth/connections')
        
        data = json.loads(response.data)
        
        assert response.status_code == 200
        assert data['success'] is True
        assert len(data['data']['connections']) > 0
    
    def test_disconnect_oauth(self, authenticated_client, oauth_user):
        """测试断开 OAuth 连接"""
        # 使用 oauth_user 的 session
        with authenticated_client.session_transaction() as sess:
            sess['user_id'] = oauth_user.id
        
        # 先设置密码，否则无法断开唯一的登录方式
        oauth_user.set_password('password123')
        from app.extensions import db
        db.session.commit()
        
        response = authenticated_client.delete('/api/oauth/github/disconnect')
        
        data = json.loads(response.data)
        
        assert response.status_code == 200
        assert data['success'] is True
