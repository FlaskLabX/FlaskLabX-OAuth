"""
OAuth 提供商基类
================

定义所有 OAuth 提供商必须实现的接口。

这个基类确保所有提供商具有统一的行为，便于管理和扩展。
"""

from abc import ABC, abstractmethod
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta


class BaseOAuthProvider(ABC):
    """
    OAuth 提供商抽象基类
    
    所有 OAuth 提供商都必须继承这个类并实现所有抽象方法。
    
    Attributes:
        name (str): 提供商名称（如 'github', 'google'）
        client_id (str): OAuth 客户端 ID
        client_secret (str): OAuth 客户端密钥
        authorize_url (str): 授权 URL
        token_url (str): 获取 token 的 URL
        user_info_url (str): 获取用户信息的 URL
        scope (str): 请求的权限范围
    """
    
    def __init__(self, client_id: str, client_secret: str):
        """
        初始化 OAuth 提供商
        
        Args:
            client_id (str): OAuth 客户端 ID
            client_secret (str): OAuth 客户端密钥
        """
        self.client_id = client_id
        self.client_secret = client_secret
    
    @property
    @abstractmethod
    def name(self) -> str:
        """提供商名称"""
        pass
    
    @property
    @abstractmethod
    def authorize_url(self) -> str:
        """授权 URL"""
        pass
    
    @property
    @abstractmethod
    def token_url(self) -> str:
        """Token URL"""
        pass
    
    @property
    @abstractmethod
    def user_info_url(self) -> str:
        """用户信息 URL"""
        pass
    
    @property
    @abstractmethod
    def scope(self) -> str:
        """权限范围"""
        pass
    
    @abstractmethod
    def get_authorize_url(self, redirect_uri: str, state: str) -> str:
        """
        生成授权 URL
        
        Args:
            redirect_uri (str): 回调 URL
            state (str): 状态参数，用于防止 CSRF 攻击
            
        Returns:
            str: 完整的授权 URL
        """
        pass
    
    @abstractmethod
    def get_access_token(self, code: str, redirect_uri: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        通过授权码获取 access token
        
        Args:
            code (str): 授权码
            redirect_uri (str): 回调 URL（必须与授权时一致）
            
        Returns:
            tuple: (token_data, error_message)
                - 成功: ({'access_token': '...', 'refresh_token': '...', 'expires_in': 3600}, None)
                - 失败: (None, error_message)
        """
        pass
    
    @abstractmethod
    def get_user_info(self, access_token: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        获取用户信息
        
        Args:
            access_token (str): 访问令牌
            
        Returns:
            tuple: (user_info, error_message)
                - 成功: ({'id': '...', 'email': '...', 'name': '...'}, None)
                - 失败: (None, error_message)
        """
        pass
    
    @abstractmethod
    def normalize_user_info(self, raw_user_info: Dict) -> Dict:
        """
        标准化用户信息
        
        将不同提供商的用户信息格式统一为标准格式。
        
        Args:
            raw_user_info (dict): 提供商返回的原始用户信息
            
        Returns:
            dict: 标准化后的用户信息
                {
                    'provider_user_id': '123456',
                    'email': 'user@example.com',
                    'username': 'username',
                    'name': 'Full Name',
                    'avatar_url': 'https://...',
                    'raw_data': {...}  # 原始数据
                }
        """
        pass
    
    def refresh_access_token(self, refresh_token: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        刷新 access token（可选实现）
        
        Args:
            refresh_token (str): 刷新令牌
            
        Returns:
            tuple: (token_data, error_message)
        """
        return None, '该提供商不支持 token 刷新'
    
    def calculate_token_expiry(self, expires_in: Optional[int]) -> Optional[datetime]:
        """
        计算 token 过期时间
        
        Args:
            expires_in (int, optional): token 有效期（秒）
            
        Returns:
            datetime: 过期时间，如果没有提供 expires_in 则返回 None
        """
        if expires_in:
            return datetime.utcnow() + timedelta(seconds=expires_in)
        return None
    
    def is_configured(self) -> bool:
        """
        检查提供商是否已正确配置
        
        Returns:
            bool: 是否已配置
        """
        return bool(self.client_id and self.client_secret)
    
    def __repr__(self):
        return f'<{self.__class__.__name__} configured={self.is_configured()}>'
