"""
应用工厂
========

创建和配置 Flask 应用实例。

采用应用工厂模式，支持：
- 多环境配置
- 扩展初始化
- 蓝图注册
- 错误处理
- CLI 命令
"""

import os
import click
from flask import Flask
from app.extensions import db, migrate
from app.config import config
from app.utils import (
    error_response,
    not_found_response,
    server_error_response
)


def create_app(config_name=None):
    """
    创建 Flask 应用实例
    
    Args:
        config_name (str, optional): 配置名称（development/testing/production）
            默认从环境变量 FLASK_ENV 获取，未设置则使用 development
    
    Returns:
        Flask: Flask 应用实例
    """
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    if config_name not in config:
        raise ValueError(
            f'无效的配置名称: {config_name}. '
            f'可用配置: {list(config.keys())}'
        )
    
    app = Flask('app')
    
    # 加载配置
    app.config.from_object(config[config_name])
    
    # 注册组件
    register_extensions(app)
    register_blueprints(app)
    register_error_handlers(app)
    register_shell_context(app)
    register_commands(app)
    
    # 打印启动信息
    with app.app_context():
        print(f'\n{"="*50}')
        print(f'Flask OAuth2 Framework')
        print(f'{"="*50}')
        print(f'环境: {config_name}')
        print(f'数据库: {app.config["SQLALCHEMY_DATABASE_URI"]}')
        print(f'{"="*50}\n')
    
    return app


def register_extensions(app):
    """
    注册 Flask 扩展
    
    Args:
        app (Flask): Flask 应用实例
    """
    db.init_app(app)
    migrate.init_app(app, db)


def register_blueprints(app):
    """
    注册蓝图
    
    Args:
        app (Flask): Flask 应用实例
    """
    from app.blueprints import api_bp
    from app.web import web_bp
    
    app.register_blueprint(api_bp)
    app.register_blueprint(web_bp)


def register_error_handlers(app):
    """
    注册错误处理器
    
    Args:
        app (Flask): Flask 应用实例
    """
    
    @app.errorhandler(400)
    def bad_request(e):
        return error_response('请求参数错误', code=400)
    
    @app.errorhandler(404)
    def not_found(e):
        return not_found_response('请求的资源不存在')
    
    @app.errorhandler(405)
    def method_not_allowed(e):
        return error_response('不支持的请求方法', code=405)
    
    @app.errorhandler(500)
    def internal_server_error(e):
        return server_error_response('服务器内部错误')
    
    @app.errorhandler(Exception)
    def handle_exception(e):
        """捕获所有未处理的异常"""
        app.logger.error(f'未处理的异常: {str(e)}', exc_info=True)
        return server_error_response('服务器内部错误')


def register_shell_context(app):
    """
    注册 Flask Shell 上下文
    
    Args:
        app (Flask): Flask 应用实例
    """
    @app.shell_context_processor
    def make_shell_context():
        from app.core.models import User, OAuthConnection
        from app.core.auth import AuthManager
        from app.oauth import OAuthManager
        
        return {
            'db': db,
            'User': User,
            'OAuthConnection': OAuthConnection,
            'AuthManager': AuthManager,
            'OAuthManager': OAuthManager,
        }


def register_commands(app):
    """
    注册 CLI 命令
    
    Args:
        app (Flask): Flask 应用实例
    """
    
    @app.cli.command()
    @click.option('--drop', is_flag=True, help='删除现有表后重新创建')
    def initdb(drop):
        """初始化数据库"""
        if drop:
            click.confirm(
                '此操作将删除所有数据，是否继续？',
                abort=True
            )
            db.drop_all()
            click.echo('✓ 已删除所有表')
        
        db.create_all()
        click.echo('✓ 数据库初始化完成')
    
    @app.cli.command()
    def routes():
        """显示所有路由"""
        from flask import url_for
        
        output = []
        for rule in app.url_map.iter_rules():
            methods = ','.join(sorted(rule.methods - {'HEAD', 'OPTIONS'}))
            output.append({
                'endpoint': rule.endpoint,
                'methods': methods,
                'path': rule.rule,
            })
        
        # 按路径排序
        output.sort(key=lambda x: x['path'])
        
        click.echo('\n可用路由：\n')
        for route in output:
            click.echo(
                f"{route['methods']:10} {route['path']:50} -> {route['endpoint']}"
            )
        click.echo(f'\n共 {len(output)} 个路由\n')
    
    @app.cli.command()
    def oauth_providers():
        """显示已配置的 OAuth 提供商"""
        from app.oauth import OAuthManager
        
        oauth_manager = OAuthManager()
        providers = oauth_manager.get_available_providers()
        
        if providers:
            click.echo('\n已配置的 OAuth 提供商：\n')
            for provider in providers:
                click.echo(f'  - {provider}')
            click.echo(f'\n共 {len(providers)} 个提供商\n')
        else:
            click.echo('\n未配置任何 OAuth 提供商\n')
            click.echo('请在 .env 文件中配置：')
            click.echo('  OAUTH_GITHUB_CLIENT_ID=...')
            click.echo('  OAUTH_GITHUB_CLIENT_SECRET=...\n')
