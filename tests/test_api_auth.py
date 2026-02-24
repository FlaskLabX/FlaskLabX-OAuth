"""
认证 API 测试
=============

测试 /api/auth/* 端点。
"""

import pytest
import json


class TestAuthAPI:
    """测试认证 API"""
    
    def test_register_success(self, client):
        """测试成功注册"""
        response = client.post('/api/auth/register', json={
            'email': 'new@example.com',
            'password': 'password123',
            'username': 'newuser'
        })
        
        data = json.loads(response.data)
        
        assert response.status_code == 201
        assert data['success'] is True
        assert data['data']['user']['email'] == 'new@example.com'
        assert data['data']['user']['username'] == 'newuser'
    
    def test_register_missing_fields(self, client):
        """测试缺少必需字段"""
        response = client.post('/api/auth/register', json={
            'email': 'new@example.com'
        })
        
        data = json.loads(response.data)
        
        assert response.status_code == 422
        assert data['success'] is False
    
    def test_register_duplicate_email(self, client, test_user):
        """测试重复邮箱"""
        response = client.post('/api/auth/register', json={
            'email': 'test@example.com',
            'password': 'password123'
        })
        
        data = json.loads(response.data)
        
        assert response.status_code == 400
        assert data['success'] is False
        assert '已被注册' in data['message']
    
    def test_login_success(self, client, test_user):
        """测试成功登录"""
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'password123'
        })
        
        data = json.loads(response.data)
        
        assert response.status_code == 200
        assert data['success'] is True
        assert data['data']['user']['email'] == 'test@example.com'
    
    def test_login_wrong_password(self, client, test_user):
        """测试错误密码"""
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'wrongpassword'
        })
        
        data = json.loads(response.data)
        
        assert response.status_code == 401
        assert data['success'] is False
    
    def test_login_nonexistent_user(self, client):
        """测试不存在的用户"""
        response = client.post('/api/auth/login', json={
            'email': 'nonexistent@example.com',
            'password': 'password123'
        })
        
        data = json.loads(response.data)
        
        assert response.status_code == 401
        assert data['success'] is False
    
    def test_logout(self, authenticated_client):
        """测试登出"""
        response = authenticated_client.post('/api/auth/logout')
        
        data = json.loads(response.data)
        
        assert response.status_code == 200
        assert data['success'] is True
    
    def test_get_current_user(self, authenticated_client, test_user):
        """测试获取当前用户"""
        response = authenticated_client.get('/api/auth/me')
        
        data = json.loads(response.data)
        
        assert response.status_code == 200
        assert data['success'] is True
        assert data['data']['user']['id'] == test_user.id
    
    def test_get_current_user_unauthorized(self, client):
        """测试未登录获取用户"""
        response = client.get('/api/auth/me')
        
        data = json.loads(response.data)
        
        assert response.status_code == 401
        assert data['success'] is False
    
    def test_update_password(self, authenticated_client):
        """测试修改密码"""
        response = authenticated_client.put('/api/auth/password', json={
            'old_password': 'password123',
            'new_password': 'newpassword123'
        })
        
        data = json.loads(response.data)
        
        assert response.status_code == 200
        assert data['success'] is True
    
    def test_update_password_wrong_old(self, authenticated_client):
        """测试错误的旧密码"""
        response = authenticated_client.put('/api/auth/password', json={
            'old_password': 'wrongpassword',
            'new_password': 'newpassword123'
        })
        
        data = json.loads(response.data)
        
        assert response.status_code == 400
        assert data['success'] is False
