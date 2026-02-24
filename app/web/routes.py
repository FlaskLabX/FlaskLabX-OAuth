"""
Web 演示路由
============

提供简单的 HTML 页面来演示 API 功能。
"""

from flask import render_template, redirect, url_for, session
from app.web import web_bp


@web_bp.route('/')
def index():
    """首页 - 展示功能列表"""
    return render_template('web/index.html')


@web_bp.route('/demo/register')
def demo_register():
    """注册演示页面"""
    return render_template('web/register.html')


@web_bp.route('/demo/login')
def demo_login():
    """登录演示页面"""
    return render_template('web/login.html')


@web_bp.route('/demo/dashboard')
def demo_dashboard():
    """用户面板演示页面"""
    return render_template('web/dashboard.html')


@web_bp.route('/demo/oauth')
def demo_oauth():
    """OAuth 演示页面"""
    return render_template('web/oauth.html')


@web_bp.route('/oauth-success')
def oauth_success():
    """OAuth 登录成功后的重定向页面"""
    return render_template('web/oauth_success.html')
