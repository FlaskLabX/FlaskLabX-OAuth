"""
GitHub OAuth 提供商
===================

实现 GitHub OAuth 2.0 认证。

文档: https://docs.github.com/en/developers/apps/building-oauth-apps/authorizing-oauth-apps
"""

import requests
from typing import Dict, Optional, Tuple
from urllib.parse import urlencode
from .base_provider import BaseOAuthProvider


class GitHubProvider(BaseOAuthProvider):
    """
    GitHub OAuth 提供商
    
    实现 GitHub OAuth 2.0 认证流程。
    
    权限范围：
    - user:email: 读取用户邮箱
    - read:user: 读取用户基本信息
    """
    
    @property
    def name(self) -> str:
        return 'github'
    
    @property
    def authorize_url(self) -> str:
        return 'https://github.com/login/oauth/authorize'
    
    @property
    def token_url(self) -> str:
        return 'https://github.com/login/oauth/access_token'
    
    @property
    def user_info_url(self) -> str:
        return 'https://api.github.com/user'
    
    @property
    def scope(self) -> str:
        return 'user:email read:user'
    
    def get_authorize_url(self, redirect_uri: str, state: str) -> str:
        """
        生成 GitHub 授权 URL
        
        Args:
            redirect_uri (str): 回调 URL
            state (str): 状态参数
            
        Returns:
            str: 授权 URL
        """
        params = {
            'client_id': self.client_id,
            'redirect_uri': redirect_uri,
            'scope': self.scope,
            'state': state,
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
        }
        
        headers = {
            'Accept': 'application/json'
        }
        
        try:
            response = requests.post(self.token_url, data=data, headers=headers, timeout=10)
            response.raise_for_status()
            
            token_data = response.json()
            
            # 检查是否有错误
            if 'error' in token_data:
                return None, token_data.get('error_description', token_data['error'])
            
            # GitHub 的 token 通常不会过期，所以没有 expires_in
            return {
                'access_token': token_data['access_token'],
                'token_type': token_data.get('token_type', 'bearer'),
                'scope': token_data.get('scope', ''),
            }, None
            
        except requests.RequestException as e:
            return None, f'获取 access token 失败: {str(e)}'
    
    def get_user_info(self, access_token: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        获取 GitHub 用户信息
        
        Args:
            access_token (str): 访问令牌
            
        Returns:
            tuple: (user_info, error_message)
        """
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Accept': 'application/json'
        }
        
        try:
            # 获取用户基本信息
            response = requests.get(self.user_info_url, headers=headers, timeout=10)
            response.raise_for_status()
            user_data = response.json()
            
            # 如果邮箱为空，尝试获取邮箱列表
            if not user_data.get('email'):
                email_response = requests.get(
                    'https://api.github.com/user/emails',
                    headers=headers,
                    timeout=10
                )
                if email_response.status_code == 200:
                    emails = email_response.json()
                    # 获取主邮箱
                    primary_email = next(
                        (e['email'] for e in emails if e.get('primary')),
                        emails[0]['email'] if emails else None
                    )
                    user_data['email'] = primary_email
            
            return user_data, None
            
        except requests.RequestException as e:
            return None, f'获取用户信息失败: {str(e)}'
    
    def normalize_user_info(self, raw_user_info: Dict) -> Dict:
        """
        标准化 GitHub 用户信息
        
        Args:
            raw_user_info (dict): GitHub 返回的原始用户信息
            
        Returns:
            dict: 标准化后的用户信息
        """
        return {
            'provider_user_id': str(raw_user_info['id']),
            'email': raw_user_info.get('email'),
            'username': raw_user_info.get('login'),
            'name': raw_user_info.get('name') or raw_user_info.get('login'),
            'avatar_url': raw_user_info.get('avatar_url'),
            'profile_url': raw_user_info.get('html_url'),
            'bio': raw_user_info.get('bio'),
            'location': raw_user_info.get('location'),
            'raw_data': raw_user_info
        }
