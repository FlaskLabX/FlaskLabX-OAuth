# Flask OAuth2 框架设计文档

## 设计理念

- **最小化核心**: 只保留认证相关的核心功能
- **高度解耦**: 模块之间松耦合，易于替换和扩展
- **插件化**: OAuth 提供商作为插件，可动态添加
- **清晰注释**: 每个模块都有详细的文档和注释
- **标准化**: 遵循 Flask 最佳实践和 OAuth2 标准

## 核心架构

```
flask-oauth2-framework/
├── app/
│   ├── __init__.py              # 应用工厂
│   ├── config.py                # 配置管理
│   ├── extensions.py            # 扩展初始化
│   │
│   ├── core/                    # 核心模块（最小化）
│   │   ├── __init__.py
│   │   ├── auth.py              # 认证核心逻辑
│   │   └── models.py            # 核心数据模型
│   │
│   ├── oauth/                   # OAuth 模块（可插拔）
│   │   ├── __init__.py
│   │   ├── base.py              # OAuth 基类
│   │   ├── manager.py           # OAuth 管理器
│   │   └── providers/           # OAuth 提供商插件
│   │       ├── __init__.py
│   │       ├── github.py
│   │       ├── google.py
│   │       └── base_provider.py # 提供商基类
│   │
│   ├── api/                     # API 路由（RESTful）
│   │   ├── __init__.py
│   │   ├── auth.py              # 认证 API
│   │   └── oauth.py             # OAuth API
│   │
│   └── utils/                   # 工具函数
│       ├── __init__.py
│       ├── decorators.py        # 装饰器
│       └── responses.py         # 统一响应格式
│
├── migrations/                  # 数据库迁移
├── tests/                       # 测试
│   ├── conftest.py
│   ├── test_auth.py
│   └── test_oauth.py
│
├── docs/                        # 文档
│   ├── API.md                   # API 文档
│   ├── OAUTH_PROVIDERS.md       # OAuth 提供商文档
│   └── CUSTOMIZATION.md         # 自定义指南
│
├── .env.example                 # 环境变量模板
├── requirements.txt             # 依赖
├── wsgi.py                      # WSGI 入口
└── README.md                    # 项目说明
```

## 核心模块说明

### 1. 应用工厂 (`app/__init__.py`)
- 创建 Flask 应用实例
- 加载配置
- 初始化扩展
- 注册蓝图
- 最小化依赖

### 2. 配置管理 (`app/config.py`)
- 环境变量驱动
- 支持多环境配置
- OAuth 提供商配置分离

### 3. 核心认证 (`app/core/`)
- `auth.py`: 用户认证逻辑（登录、注册、登出）
- `models.py`: User 模型（最小化字段）

### 4. OAuth 模块 (`app/oauth/`)
- `base_provider.py`: OAuth 提供商抽象基类
- `manager.py`: OAuth 管理器，动态加载提供商
- `providers/`: 各个 OAuth 提供商实现

### 5. API 路由 (`app/api/`)
- RESTful API 设计
- 统一的响应格式
- 清晰的错误处理

## 关键特性

### 插件化 OAuth 提供商

每个 OAuth 提供商都是独立的插件，实现统一接口：

```python
class BaseOAuthProvider:
    """OAuth 提供商基类"""
    
    def get_authorize_url(self) -> str:
        """获取授权 URL"""
        pass
    
    def get_access_token(self, code: str) -> dict:
        """通过授权码获取 access token"""
        pass
    
    def get_user_info(self, access_token: str) -> dict:
        """获取用户信息"""
        pass
```

### 统一的响应格式

```json
{
    "success": true,
    "data": {},
    "message": "操作成功",
    "code": 200
}
```

### 装饰器支持

```python
@login_required
@oauth_required(provider='github')
def protected_route():
    pass
```

## 数据模型设计

### User 模型（最小化）

```python
class User(db.Model):
    """用户模型 - 核心字段"""
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True)
    password_hash = db.Column(db.String(128))  # 可选，支持传统登录
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
```

### OAuthConnection 模型（解耦设计）

```python
class OAuthConnection(db.Model):
    """OAuth 连接 - 支持多个 OAuth 账户"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    provider = db.Column(db.String(20))  # github, google, etc.
    provider_user_id = db.Column(db.String(128))
    access_token = db.Column(db.String(256))
    refresh_token = db.Column(db.String(256))
    expires_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('provider', 'provider_user_id'),
    )
```

## API 端点设计

### 认证 API

```
POST   /api/auth/register          # 注册
POST   /api/auth/login             # 登录
POST   /api/auth/logout            # 登出
GET    /api/auth/me                # 获取当前用户信息
```

### OAuth API

```
GET    /api/oauth/{provider}/login           # 发起 OAuth 登录
GET    /api/oauth/{provider}/callback        # OAuth 回调
POST   /api/oauth/{provider}/connect         # 连接 OAuth 账户
DELETE /api/oauth/{provider}/disconnect      # 断开 OAuth 连接
GET    /api/oauth/connections                # 获取已连接的 OAuth 账户
```

## 配置示例

### 环境变量 (`.env.example`)

```env
# Flask
FLASK_APP=wsgi.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here

# Database
DATABASE_URL=sqlite:///app.db

# OAuth Providers (可选配置)
OAUTH_GITHUB_CLIENT_ID=
OAUTH_GITHUB_CLIENT_SECRET=

OAUTH_GOOGLE_CLIENT_ID=
OAUTH_GOOGLE_CLIENT_SECRET=
```

### 动态加载 OAuth 提供商

```python
# 只加载配置了的提供商
oauth_manager = OAuthManager()
oauth_manager.auto_discover_providers()  # 自动发现并加载
```

## 扩展性设计

### 添加新的 OAuth 提供商

1. 在 `app/oauth/providers/` 创建新文件
2. 继承 `BaseOAuthProvider`
3. 实现必需的方法
4. 添加环境变量配置
5. 自动被框架发现和加载

### 自定义认证逻辑

```python
# 可以轻松替换或扩展
from app.core.auth import AuthManager

class CustomAuthManager(AuthManager):
    def authenticate(self, **kwargs):
        # 自定义认证逻辑
        pass
```

## 依赖最小化

### 核心依赖

```
Flask>=3.0.0
Flask-SQLAlchemy>=3.0.0
Flask-Migrate>=4.0.0
python-dotenv>=1.0.0
requests>=2.31.0          # OAuth HTTP 请求
PyJWT>=2.8.0              # JWT token（可选）
```

### 可选依赖

```
Flask-Login>=0.6.0        # 如果需要 session 管理
Flask-CORS>=4.0.0         # 如果需要 CORS 支持
```

## 测试策略

- 单元测试：每个模块独立测试
- 集成测试：OAuth 流程端到端测试
- Mock 外部 API 调用
- 测试覆盖率 > 80%

## 文档要求

每个模块都包含：
1. 模块级文档字符串
2. 函数/类的详细注释
3. 参数和返回值说明
4. 使用示例
5. 异常说明

## 下一步实施计划

1. ✅ 设计架构文档
2. 🔄 创建核心模块
3. 🔄 实现 OAuth 基础设施
4. 🔄 添加 GitHub/Google 提供商
5. 🔄 编写 API 文档
6. 🔄 添加测试
7. 🔄 编写使用指南

---

**设计版本**: v1.0  
**更新时间**: 2026-02-24
