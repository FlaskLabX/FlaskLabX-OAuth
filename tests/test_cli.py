"""
CLI 命令测试
============

测试 Flask CLI 命令。
"""

import pytest
from app.extensions import db
from app.core.models import User


class TestCLI:
    """测试 CLI 命令"""
    
    def test_initdb_command(self, runner, app):
        """测试 initdb 命令"""
        with app.app_context():
            db.drop_all()
        
        result = runner.invoke(args=['initdb'])
        
        assert '数据库初始化完成' in result.output
        assert result.exit_code == 0
    
    def test_initdb_with_drop(self, runner, app):
        """测试 initdb --drop 命令"""
        result = runner.invoke(args=['initdb', '--drop'], input='y\n')
        
        assert '是否继续' in result.output
        assert '已删除所有表' in result.output
        assert '数据库初始化完成' in result.output
        assert result.exit_code == 0
    
    def test_routes_command(self, runner):
        """测试 routes 命令"""
        result = runner.invoke(args=['routes'])
        
        assert '可用路由' in result.output
        assert '/api/auth/register' in result.output
        assert '/api/auth/login' in result.output
        assert result.exit_code == 0
    
    def test_oauth_providers_command(self, runner):
        """测试 oauth-providers 命令"""
        result = runner.invoke(args=['oauth-providers'])
        
        assert 'OAuth 提供商' in result.output or '未配置' in result.output
        assert result.exit_code == 0
