"""
认证管理器
==========

提供核心的认证功能，包括用户注册、登录、验证等。

设计原则：
- 职责单一
- 易于测试
- 可扩展
"""

from typing import Optional, Tuple
from app.extensions import db
from .models import User


class AuthManager:
    """
    认证管理器
    
    负责处理用户认证相关的核心逻辑。
    
    Methods:
        register: 注册新用户
        authenticate: 验证用户凭据
        get_user_by_email: 通过邮箱获取用户
        get_user_by_id: 通过 ID 获取用户
    """
    
    @staticmethod
    def register(email: str, password: str, username: Optional[str] = None) -> Tuple[Optional[User], Optional[str]]:
        """
        注册新用户
        
        Args:
            email (str): 用户邮箱
            password (str): 用户密码
            username (str, optional): 用户名
            
        Returns:
            tuple: (User对象, 错误信息)
                - 成功: (User, None)
                - 失败: (None, error_message)
        """
        # 验证邮箱格式
        email = email.lower().strip()
        if not email or '@' not in email:
            return None, '邮箱格式不正确'
        
        # 验证密码强度
        if not password or len(password) < 6:
            return None, '密码长度至少为 6 位'
        
        # 检查邮箱是否已存在
        if User.query.filter_by(email=email).first():
            return None, '该邮箱已被注册'
        
        # 检查用户名是否已存在
        if username:
            username = username.strip()
            if User.query.filter_by(username=username).first():
                return None, '该用户名已被使用'
        
        # 创建用户
        try:
            user = User(email=email, username=username)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            return user, None
        except Exception as e:
            db.session.rollback()
            return None, f'注册失败: {str(e)}'
    
    @staticmethod
    def authenticate(email: str, password: str) -> Tuple[Optional[User], Optional[str]]:
        """
        验证用户凭据
        
        Args:
            email (str): 用户邮箱
            password (str): 用户密码
            
        Returns:
            tuple: (User对象, 错误信息)
                - 成功: (User, None)
                - 失败: (None, error_message)
        """
        email = email.lower().strip()
        
        # 查找用户
        user = User.query.filter_by(email=email).first()
        if not user:
            return None, '邮箱或密码错误'
        
        # 检查用户是否激活
        if not user.is_active:
            return None, '账户已被禁用'
        
        # 检查是否设置了密码
        if not user.has_password():
            return None, '该账户使用第三方登录，请使用对应的登录方式'
        
        # 验证密码
        if not user.verify_password(password):
            return None, '邮箱或密码错误'
        
        # 更新最后登录时间
        user.update_last_login()
        
        return user, None
    
    @staticmethod
    def get_user_by_email(email: str) -> Optional[User]:
        """
        通过邮箱获取用户
        
        Args:
            email (str): 用户邮箱
            
        Returns:
            User: 用户对象，不存在则返回 None
        """
        email = email.lower().strip()
        return User.query.filter_by(email=email).first()
    
    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[User]:
        """
        通过 ID 获取用户
        
        Args:
            user_id (int): 用户 ID
            
        Returns:
            User: 用户对象，不存在则返回 None
        """
        return User.query.get(user_id)
    
    @staticmethod
    def get_user_by_username(username: str) -> Optional[User]:
        """
        通过用户名获取用户
        
        Args:
            username (str): 用户名
            
        Returns:
            User: 用户对象，不存在则返回 None
        """
        username = username.strip()
        return User.query.filter_by(username=username).first()
    
    @staticmethod
    def update_password(user: User, old_password: str, new_password: str) -> Tuple[bool, Optional[str]]:
        """
        更新用户密码
        
        Args:
            user (User): 用户对象
            old_password (str): 旧密码
            new_password (str): 新密码
            
        Returns:
            tuple: (是否成功, 错误信息)
        """
        # 验证旧密码
        if not user.verify_password(old_password):
            return False, '原密码错误'
        
        # 验证新密码强度
        if not new_password or len(new_password) < 6:
            return False, '新密码长度至少为 6 位'
        
        # 更新密码
        try:
            user.set_password(new_password)
            db.session.commit()
            return True, None
        except Exception as e:
            db.session.rollback()
            return False, f'密码更新失败: {str(e)}'
    
    @staticmethod
    def deactivate_user(user: User) -> bool:
        """
        停用用户账户
        
        Args:
            user (User): 用户对象
            
        Returns:
            bool: 是否成功
        """
        try:
            user.is_active = False
            db.session.commit()
            return True
        except Exception:
            db.session.rollback()
            return False
    
    @staticmethod
    def activate_user(user: User) -> bool:
        """
        激活用户账户
        
        Args:
            user (User): 用户对象
            
        Returns:
            bool: 是否成功
        """
        try:
            user.is_active = True
            db.session.commit()
            return True
        except Exception:
            db.session.rollback()
            return False
