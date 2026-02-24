"""
核心数据模型
============

定义应用的核心数据模型，保持最小化设计。

设计原则：
- 只包含认证必需的字段
- 支持扩展但不强制
- 清晰的关系定义
"""

from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db


class User(db.Model):
    """
    用户模型
    
    核心用户表，只包含认证必需的字段。
    支持传统密码登录和 OAuth 登录。
    
    Attributes:
        id (int): 用户唯一标识
        email (str): 用户邮箱，唯一索引
        username (str): 用户名，唯一索引，可选
        password_hash (str): 密码哈希，可选（OAuth 用户可能没有密码）
        created_at (datetime): 创建时间
        updated_at (datetime): 更新时间
        is_active (bool): 账户是否激活
        last_login (datetime): 最后登录时间
    
    Relationships:
        oauth_connections: 关联的 OAuth 账户列表
    """
    
    __tablename__ = 'user'
    
    # 基础字段
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=True, index=True)
    password_hash = db.Column(db.String(128), nullable=True)
    
    # 时间戳
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    
    # 状态字段
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # 关系
    oauth_connections = db.relationship(
        'OAuthConnection',
        back_populates='user',
        cascade='all, delete-orphan',
        lazy='dynamic'
    )
    
    def __repr__(self):
        return f'<User {self.email}>'
    
    def set_password(self, password):
        """
        设置用户密码
        
        Args:
            password (str): 明文密码
        """
        self.password_hash = generate_password_hash(password)
    
    def verify_password(self, password):
        """
        验证密码
        
        Args:
            password (str): 待验证的明文密码
            
        Returns:
            bool: 密码是否正确
        """
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)
    
    def has_password(self):
        """
        检查用户是否设置了密码
        
        Returns:
            bool: 是否有密码
        """
        return self.password_hash is not None
    
    def update_last_login(self):
        """更新最后登录时间"""
        self.last_login = datetime.utcnow()
        db.session.commit()
    
    def to_dict(self, include_sensitive=False):
        """
        转换为字典
        
        Args:
            include_sensitive (bool): 是否包含敏感信息
            
        Returns:
            dict: 用户信息字典
        """
        data = {
            'id': self.id,
            'email': self.email,
            'username': self.username,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'is_active': self.is_active,
            'has_password': self.has_password(),
        }
        
        if include_sensitive:
            data['oauth_connections'] = [
                conn.to_dict() for conn in self.oauth_connections
            ]
        
        return data


class OAuthConnection(db.Model):
    """
    OAuth 连接模型
    
    存储用户与 OAuth 提供商的连接信息。
    一个用户可以连接多个 OAuth 提供商。
    
    Attributes:
        id (int): 连接唯一标识
        user_id (int): 关联的用户 ID
        provider (str): OAuth 提供商名称（github, google 等）
        provider_user_id (str): 提供商平台的用户 ID
        access_token (str): 访问令牌
        refresh_token (str): 刷新令牌（可选）
        token_expires_at (datetime): 令牌过期时间（可选）
        profile_data (str): 提供商返回的用户资料（JSON 格式）
        created_at (datetime): 创建时间
        updated_at (datetime): 更新时间
    
    Relationships:
        user: 关联的用户对象
    """
    
    __tablename__ = 'oauth_connection'
    
    # 基础字段
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # OAuth 信息
    provider = db.Column(db.String(20), nullable=False, index=True)
    provider_user_id = db.Column(db.String(128), nullable=False)
    
    # Token 信息
    access_token = db.Column(db.String(512), nullable=False)
    refresh_token = db.Column(db.String(512), nullable=True)
    token_expires_at = db.Column(db.DateTime, nullable=True)
    
    # 用户资料（JSON 字符串）
    profile_data = db.Column(db.Text, nullable=True)
    
    # 时间戳
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    user = db.relationship('User', back_populates='oauth_connections')
    
    # 唯一约束：同一个提供商的同一个用户只能连接一次
    __table_args__ = (
        db.UniqueConstraint('provider', 'provider_user_id', name='uq_provider_user'),
    )
    
    def __repr__(self):
        return f'<OAuthConnection {self.provider}:{self.provider_user_id}>'
    
    def is_token_expired(self):
        """
        检查 token 是否过期
        
        Returns:
            bool: token 是否过期（如果没有过期时间，返回 False）
        """
        if not self.token_expires_at:
            return False
        return datetime.utcnow() >= self.token_expires_at
    
    def update_token(self, access_token, refresh_token=None, expires_at=None):
        """
        更新 token 信息
        
        Args:
            access_token (str): 新的访问令牌
            refresh_token (str, optional): 新的刷新令牌
            expires_at (datetime, optional): 令牌过期时间
        """
        self.access_token = access_token
        if refresh_token:
            self.refresh_token = refresh_token
        if expires_at:
            self.token_expires_at = expires_at
        self.updated_at = datetime.utcnow()
        db.session.commit()
    
    def to_dict(self, include_tokens=False):
        """
        转换为字典
        
        Args:
            include_tokens (bool): 是否包含 token 信息（敏感）
            
        Returns:
            dict: 连接信息字典
        """
        data = {
            'id': self.id,
            'provider': self.provider,
            'provider_user_id': self.provider_user_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_token_expired': self.is_token_expired(),
        }
        
        if include_tokens:
            data['access_token'] = self.access_token
            data['refresh_token'] = self.refresh_token
            data['token_expires_at'] = self.token_expires_at.isoformat() if self.token_expires_at else None
        
        return data
