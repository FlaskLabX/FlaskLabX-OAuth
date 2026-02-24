"""
OAuth 管理器
============

统一管理所有 OAuth 提供商，提供高层次的 OAuth 操作接口。

设计特点：
- 自动发现和加载提供商
- 统一的错误处理
- 简化的 OAuth 流程
"""

import os
import json
from typing import Dict, Optional, Tuple
from datetime import datetime
from app.extensions import db
from app.core.models import User, OAuthConnection
from .providers import AVAILABLE_PROVIDERS


class OAuthManager:
    """
    OAuth 管理器
    
    负责管理所有 OAuth 提供商，提供统一的接口。
    
    Attributes:
        providers (dict): 已加载的提供商实例
    """
    
    def __init__(self):
        """初始化 OAuth 管理器"""
        self.providers = {}
        self._load_providers()
    
    def _load_providers(self):
        """
        从环境变量加载 OAuth 提供商配置
        
        环境变量格式：
        - OAUTH_GITHUB_CLIENT_ID
        - OAUTH_GITHUB_CLIENT_SECRET
        - OAUTH_GOOGLE_CLIENT_ID
        - OAUTH_GOOGLE_CLIENT_SECRET
        """
        for provider_name, provider_class in AVAILABLE_PROVIDERS.items():
            # 构造环境变量名
            env_prefix = f'OAUTH_{provider_name.upper()}'
            client_id = os.getenv(f'{env_prefix}_CLIENT_ID')
            client_secret = os.getenv(f'{env_prefix}_CLIENT_SECRET')
            
            # 如果配置了，则加载该提供商
            if client_id and client_secret:
                provider = provider_class(client_id, client_secret)
                self.providers[provider_name] = provider
                print(f'✓ 已加载 OAuth 提供商: {provider_name}')
    
    def get_provider(self, provider_name: str):
        """
        获取指定的 OAuth 提供商
        
        Args:
            provider_name (str): 提供商名称
            
        Returns:
            BaseOAuthProvider: 提供商实例
            
        Raises:
            ValueError: 如果提供商不存在或未配置
        """
        if provider_name not in self.providers:
            raise ValueError(f'OAuth 提供商 "{provider_name}" 未配置或不存在')
        return self.providers[provider_name]
    
    def is_provider_available(self, provider_name: str) -> bool:
        """
        检查提供商是否可用
        
        Args:
            provider_name (str): 提供商名称
            
        Returns:
            bool: 是否可用
        """
        return provider_name in self.providers
    
    def get_available_providers(self) -> list:
        """
        获取所有可用的提供商列表
        
        Returns:
            list: 提供商名称列表
        """
        return list(self.providers.keys())
    
    def authenticate(
        self,
        provider_name: str,
        code: str,
        redirect_uri: str
    ) -> Tuple[Optional[User], Optional[str]]:
        """
        通过 OAuth 认证用户
        
        完整的 OAuth 认证流程：
        1. 获取 access token
        2. 获取用户信息
        3. 查找或创建用户
        4. 创建或更新 OAuth 连接
        
        Args:
            provider_name (str): 提供商名称
            code (str): 授权码
            redirect_uri (str): 回调 URL
            
        Returns:
            tuple: (User对象, 错误信息)
                - 成功: (User, None)
                - 失败: (None, error_message)
        """
        try:
            provider = self.get_provider(provider_name)
        except ValueError as e:
            return None, str(e)
        
        # 1. 获取 access token
        token_data, error = provider.get_access_token(code, redirect_uri)
        if error:
            return None, error
        
        access_token = token_data['access_token']
        refresh_token = token_data.get('refresh_token')
        expires_in = token_data.get('expires_in')
        
        # 2. 获取用户信息
        raw_user_info, error = provider.get_user_info(access_token)
        if error:
            return None, error
        
        # 3. 标准化用户信息
        user_info = provider.normalize_user_info(raw_user_info)
        
        # 4. 查找或创建用户
        user, error = self._find_or_create_user(
            provider_name,
            user_info,
            access_token,
            refresh_token,
            expires_in
        )
        
        return user, error
    
    def _find_or_create_user(
        self,
        provider_name: str,
        user_info: Dict,
        access_token: str,
        refresh_token: Optional[str],
        expires_in: Optional[int]
    ) -> Tuple[Optional[User], Optional[str]]:
        """
        查找或创建用户，并创建/更新 OAuth 连接
        
        Args:
            provider_name (str): 提供商名称
            user_info (dict): 标准化后的用户信息
            access_token (str): 访问令牌
            refresh_token (str, optional): 刷新令牌
            expires_in (int, optional): token 有效期（秒）
            
        Returns:
            tuple: (User对象, 错误信息)
        """
        provider_user_id = user_info['provider_user_id']
        email = user_info.get('email')
        
        if not email:
            return None, '无法获取用户邮箱，请确保授权了邮箱权限'
        
        try:
            # 查找是否已存在该 OAuth 连接
            oauth_conn = OAuthConnection.query.filter_by(
                provider=provider_name,
                provider_user_id=provider_user_id
            ).first()
            
            if oauth_conn:
                # 已存在连接，更新 token
                provider = self.get_provider(provider_name)
                expires_at = provider.calculate_token_expiry(expires_in)
                oauth_conn.update_token(access_token, refresh_token, expires_at)
                oauth_conn.profile_data = json.dumps(user_info['raw_data'])
                db.session.commit()
                return oauth_conn.user, None
            
            # 查找是否已存在该邮箱的用户
            user = User.query.filter_by(email=email).first()
            
            if not user:
                # 创建新用户
                username = user_info.get('username')
                # 确保用户名唯一
                if username and User.query.filter_by(username=username).first():
                    username = f"{username}_{provider_name}"
                
                user = User(
                    email=email,
                    username=username,
                    is_active=True
                )
                db.session.add(user)
                db.session.flush()  # 获取 user.id
            
            # 创建 OAuth 连接
            provider = self.get_provider(provider_name)
            expires_at = provider.calculate_token_expiry(expires_in)
            
            oauth_conn = OAuthConnection(
                user_id=user.id,
                provider=provider_name,
                provider_user_id=provider_user_id,
                access_token=access_token,
                refresh_token=refresh_token,
                token_expires_at=expires_at,
                profile_data=json.dumps(user_info['raw_data'])
            )
            db.session.add(oauth_conn)
            
            # 更新用户最后登录时间
            user.update_last_login()
            
            db.session.commit()
            return user, None
            
        except Exception as e:
            db.session.rollback()
            return None, f'认证失败: {str(e)}'
    
    def connect_oauth_account(
        self,
        user: User,
        provider_name: str,
        code: str,
        redirect_uri: str
    ) -> Tuple[bool, Optional[str]]:
        """
        为已登录用户连接 OAuth 账户
        
        Args:
            user (User): 当前用户
            provider_name (str): 提供商名称
            code (str): 授权码
            redirect_uri (str): 回调 URL
            
        Returns:
            tuple: (是否成功, 错误信息)
        """
        try:
            provider = self.get_provider(provider_name)
        except ValueError as e:
            return False, str(e)
        
        # 获取 access token
        token_data, error = provider.get_access_token(code, redirect_uri)
        if error:
            return False, error
        
        access_token = token_data['access_token']
        refresh_token = token_data.get('refresh_token')
        expires_in = token_data.get('expires_in')
        
        # 获取用户信息
        raw_user_info, error = provider.get_user_info(access_token)
        if error:
            return False, error
        
        user_info = provider.normalize_user_info(raw_user_info)
        provider_user_id = user_info['provider_user_id']
        
        try:
            # 检查该 OAuth 账户是否已被其他用户使用
            existing_conn = OAuthConnection.query.filter_by(
                provider=provider_name,
                provider_user_id=provider_user_id
            ).first()
            
            if existing_conn and existing_conn.user_id != user.id:
                return False, '该 OAuth 账户已被其他用户绑定'
            
            if existing_conn:
                # 更新现有连接
                expires_at = provider.calculate_token_expiry(expires_in)
                existing_conn.update_token(access_token, refresh_token, expires_at)
                existing_conn.profile_data = json.dumps(user_info['raw_data'])
                db.session.commit()
                return True, None
            
            # 创建新连接
            expires_at = provider.calculate_token_expiry(expires_in)
            oauth_conn = OAuthConnection(
                user_id=user.id,
                provider=provider_name,
                provider_user_id=provider_user_id,
                access_token=access_token,
                refresh_token=refresh_token,
                token_expires_at=expires_at,
                profile_data=json.dumps(user_info['raw_data'])
            )
            db.session.add(oauth_conn)
            db.session.commit()
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, f'连接失败: {str(e)}'
    
    def disconnect_oauth_account(
        self,
        user: User,
        provider_name: str
    ) -> Tuple[bool, Optional[str]]:
        """
        断开用户的 OAuth 连接
        
        Args:
            user (User): 用户对象
            provider_name (str): 提供商名称
            
        Returns:
            tuple: (是否成功, 错误信息)
        """
        try:
            oauth_conn = OAuthConnection.query.filter_by(
                user_id=user.id,
                provider=provider_name
            ).first()
            
            if not oauth_conn:
                return False, '未找到该 OAuth 连接'
            
            # 检查是否是唯一的登录方式
            if not user.has_password() and user.oauth_connections.count() == 1:
                return False, '这是您唯一的登录方式，无法断开。请先设置密码。'
            
            db.session.delete(oauth_conn)
            db.session.commit()
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, f'断开连接失败: {str(e)}'
    
    def get_user_connections(self, user: User) -> list:
        """
        获取用户的所有 OAuth 连接
        
        Args:
            user (User): 用户对象
            
        Returns:
            list: OAuth 连接列表
        """
        return [conn.to_dict() for conn in user.oauth_connections]
