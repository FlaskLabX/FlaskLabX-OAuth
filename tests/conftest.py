"""
测试配置
========

Pytest 配置文件，提供测试 fixtures。
"""

import os
import pytest

# 设置测试环境变量
os.environ['OAUTH_GITHUB_CLIENT_ID'] = 'test_github_id'
os.environ['OAUTH_GITHUB_CLIENT_SECRET'] = 'test_github_secret'
os.environ['OAUTH_GOOGLE_CLIENT_ID'] = 'test_google_id'
os.environ['OAUTH_GOOGLE_CLIENT_SECRET'] = 'test_google_secret'

from app import create_app
from app.extensions import db
from app.core.models import User, OAuthConnection


@pytest.fixture
def app():
    """创建测试应用"""
    app = create_app('testing')
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """创建测试客户端"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """创建 CLI 测试运行器"""
    return app.test_cli_runner()


@pytest.fixture
def test_user(app):
    """创建测试用户"""
    user = User(
        email='test@example.com',
        username='testuser',
        is_active=True
    )
    user.set_password('password123')
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def oauth_user(app):
    """创建 OAuth 用户（无密码）"""
    user = User(
        email='oauth@example.com',
        username='oauthuser',
        is_active=True
    )
    db.session.add(user)
    db.session.commit()
    
    # 添加 OAuth 连接
    connection = OAuthConnection(
        user_id=user.id,
        provider='github',
        provider_user_id='123456',
        access_token='test_token',
        profile_data='{"name": "Test User"}'
    )
    db.session.add(connection)
    db.session.commit()
    
    return user


@pytest.fixture
def authenticated_client(client, test_user):
    """创建已认证的客户端"""
    with client.session_transaction() as sess:
        sess['user_id'] = test_user.id
    return client
