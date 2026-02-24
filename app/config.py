"""
配置管理
========

管理应用的配置，支持多环境配置。

环境：
- development: 开发环境
- testing: 测试环境
- production: 生产环境
"""

import os
import sys
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

# SQLite URI compatible
WIN = sys.platform.startswith('win')
if WIN:
    prefix = 'sqlite:///'
else:
    prefix = 'sqlite:////'


class BaseConfig:
    """
    基础配置
    
    所有环境共享的配置项。
    """
    # Flask 核心配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Session 配置
    SESSION_COOKIE_NAME = 'oauth_session'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        prefix + os.path.join(basedir, 'data.db')
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_RECORD_QUERIES = True
    SQLALCHEMY_ECHO = False
    
    # JSON 配置
    JSON_AS_ASCII = False  # 支持中文
    JSON_SORT_KEYS = False


class DevelopmentConfig(BaseConfig):
    """
    开发环境配置
    """
    DEBUG = True
    SQLALCHEMY_ECHO = False  # 打印 SQL 语句


class TestingConfig(BaseConfig):
    """
    测试环境配置
    """
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'  # 使用内存数据库
    WTF_CSRF_ENABLED = False


class ProductionConfig(BaseConfig):
    """
    生产环境配置
    """
    DEBUG = False
    
    # Session 安全配置
    SESSION_COOKIE_SECURE = True  # 仅 HTTPS
    SESSION_COOKIE_SAMESITE = 'Strict'
    
    def __init__(self):
        # 生产环境必须设置 SECRET_KEY
        if not os.getenv('SECRET_KEY'):
            raise ValueError('生产环境必须设置 SECRET_KEY 环境变量')


# 配置映射
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
