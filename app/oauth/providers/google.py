"""
Google OAuth 提供商
===================

实现 Google OAuth 2.0 认证。

文档: https://developers.google.com/identity/protocols/oauth2
"""

import requests
from typing import Dict, Optional, Tuple
from urllib.parse import urlencode
from .base_provider import BaseOAuthProvider


class GoogleProvider(BaseOAuthProvider):
    """
    Google OAuth 提供商
    
    实现 Google OAuth 2.0 认证流程。
    
    权限范围：
    - openid: OpenID Connect
    - email: 读取用户邮箱
    - profile: 读取用户基本资料
    """
    
    @property
    def name(self) -> str:
        return 'google'
    
    @property
    def authorize_url(self) -> str:
        return 'https://accounts.google.com/o/oauth2/v2/auth'
    
    @property
    def token_url(self) -> str:
        return 'https://oauth2.googleapis.com/token'
    
    @property
    def user_info_url(self) -> str:
        return 'https://www.googleapis.com/oauth2/v2/userinfo'
    
    @property
    def scope(self) -> str:
        return 'openid email profile'
    
    def get_authorize_url(self, redirect_uri: str, state: str) -> str:
        """
        生成 Google 授权 URL
        
        Args:
            redirect_uri (str): 回调 URL
            state (str): 状态参数
            
        Returns:
            str: 授权 URL
        """
        params = {
            'client_id': self.client_id,
            'redirect_uri': redirect_uri,
            'response_type': 'code',
            'scope': self.scope,
            'state': state,
            'access_type': 'offline',  # 获取 refresh_token
            'prompt': 'consent',  # 强制显示授权页面以获取 refresh_token
        }
        return f'{self.authorize_url}?{urlencode(params)}'
    
    def get_access_token(self, code: str, redirect_uri: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        通过授权码获取 access token
        
        Args:
            code (str): 授权码
            redirect_uri (str): 回调 URL
            
        Returns:
            tuple: (token_data, error_message)
        """
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'code': code,
            'redirect_uri': redirect_uri,
            'grant_type': 'authorization_code',
        }
        
        try:
            response = requests.post(self.token_url, data=data, timeout=10)
            response.raise_for_status()
            
            token_data = response.json()
            
            # 检查是否有错误
            if 'error' in token_data:
                return None, token_data.get('error_description', token_data['error'])
            
            return {
                'access_token': token_data['access_token'],
                'refresh_token': token_data.get('refresh_token'),
                'expires_in': token_data.get('expires_in'),
                'token_type': token_data.get('token_type', 'Bearer'),
                'scope': token_data.get('scope', ''),
            }, None
            
        except requests.RequestException as e:
            return None, f'获取 access token 失败: {str(e)}'
    
    def get_user_info(self, access_token: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        获取 Google 用户信息
        
        Args:
            access_token (str): 访问令牌
            
        Returns:
            tuple: (user_info, error_message)
        """
        headers = {
            'Authorization': f'Bearer {access_token}'
        }
        
        try:
            response = requests.get(self.user_info_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            user_data = response.json()
            
            # 检查是否有错误
            if 'error' in user_data:
                return None, user_data.get('error_description', user_data['error'])
            
            return user_data, None
            
        except requests.RequestException as e:
            return None, f'获取用户信息失败: {str(e)}'
    
    def normalize_user_info(self, raw_user_info: Dict) -> Dict:
        """
        标准化 Google 用户信息
        
        Args:
            raw_user_info (dict): Google 返回的原始用户信息
            
        Returns:
            dict: 标准化后的用户信息
        """
        return {
            'provider_user_id': raw_user_info['id'],
            'email': raw_user_info.get('email'),
            'username': raw_user_info.get('email', '').split('@')[0],  # 使用邮箱前缀作为用户名
            'name': raw_user_info.get('name'),
            'avatar_url': raw_user_info.get('picture'),
            'profile_url': None,  # Google 不提供个人主页
            'email_verified': raw_user_info.get('verified_email', False),
            'locale': raw_user_info.get('locale'),
            'raw_data': raw_user_info
        }
    
    def refresh_access_token(self, refresh_token: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        刷新 access token
        
        Args:
            refresh_token (str): 刷新令牌
            
        Returns:
            tuple: (token_data, error_message)
        """
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'refresh_token': refresh_token,
            'grant_type': 'refresh_token',
        }
        
        try:
            response = requests.post(self.token_url, data=data, timeout=10)
            response.raise_for_status()
            
            token_data = response.json()
            
            if 'error' in token_data:
                return None, token_data.get('error_description', token_data['error'])
            
            return {
                'access_token': token_data['access_token'],
                'expires_in': token_data.get('expires_in'),
                'token_type': token_data.get('token_type', 'Bearer'),
            }, None
            
        except requests.RequestException as e:
            return None, f'刷新 access token 失败: {str(e)}'
