# 最终项目结构

## 完整目录树

```
flask-oauth2-framework/
├── app/
│   ├── __init__.py              # 应用工厂
│   ├── config.py                # 配置管理
│   ├── extensions.py            # 扩展初始化（SQLAlchemy, Migrate）
│   │
│   ├── core/                    # 核心认证模块
│   │   ├── __init__.py
│   │   ├── auth.py              # AuthManager - 认证管理器
│   │   └── models.py            # User, OAuthConnection 模型
│   │
│   ├── oauth/                   # OAuth 模块（插件化）
│   │   ├── __init__.py
│   │   ├── manager.py           # OAuthManager - OAuth 管理器
│   │   └── providers/           # OAuth 提供商插件
│   │       ├── __init__.py
│   │       ├── base_provider.py # BaseOAuthProvider - 提供商基类
│   │       ├── github.py        # GitHubProvider
│   │       └── google.py        # GoogleProvider
│   │
│   ├── blueprints/              # 蓝图（路由层）
│   │   ├── __init__.py
│   │   └── api/                 # RESTful API
│   │       ├── __init__.py
│   │       ├── auth.py          # 认证 API
│   │       └── oauth.py         # OAuth API
│   │
│   ├── utils/                   # 工具函数
│   │   ├── __init__.py
│   │   ├── responses.py         # 统一响应格式
│   │   └── decorators.py        # 装饰器（login_required 等）
│   │
│   └── web/                     # Web 演示模块（可选）
│       ├── __init__.py
│       ├── routes.py            # Web 路由
│       └── templates/
│           └── web/
│               ├── base.html
│               ├── index.html
│               ├── register.html
│               ├── login.html
│               ├── oauth.html
│               ├── oauth_success.html
│               └── dashboard.html
│
├── docs/                        # 文档
│   └── API.md                   # API 文档
│
├── migrations/                  # 数据库迁移文件
│
├── tests/                       # 测试（待添加）
│   ├── conftest.py
│   ├── test_auth.py
│   └── test_oauth.py
│
├── .env.example                 # 环境变量模板
├── .gitignore                   # Git 忽略文件
├── requirements.txt             # Python 依赖
├── wsgi.py                      # WSGI 入口
├── README.md                    # 项目说明
│
└── 文档/
    ├── FRAMEWORK_DESIGN.md      # 框架设计文档
    ├── API.md                   # API 文档
    ├── MIGRATION_GUIDE.md       # 迁移指南
    ├── CLEANUP_SUMMARY.md       # 清理总结
    ├── WEB_DEMO_GUIDE.md        # Web 演示指南
    └── ISSUES.md                # 原项目问题清单
```

## 模块说明

### 核心模块（必需）

#### 1. app/core/ - 核心认证

**auth.py** - AuthManager 认证管理器
- `register()` - 用户注册
- `authenticate()` - 用户认证
- `get_user_by_email()` - 获取用户
- `update_password()` - 修改密码
- `activate_user()` / `deactivate_user()` - 激活/停用

**models.py** - 数据模型
- `User` - 用户模型（最小化设计）
- `OAuthConnection` - OAuth 连接模型

#### 2. app/oauth/ - OAuth 模块

**manager.py** - OAuthManager
- `authenticate()` - OAuth 认证流程
- `connect_oauth_account()` - 连接 OAuth 账户
- `disconnect_oauth_account()` - 断开连接
- `get_user_connections()` - 获取连接列表

**providers/** - OAuth 提供商插件
- `base_provider.py` - 抽象基类
- `github.py` - GitHub OAuth
- `google.py` - Google OAuth

#### 3. app/blueprints/api/ - RESTful API

**auth.py** - 认证 API
- `POST /api/auth/register` - 注册
- `POST /api/auth/login` - 登录
- `POST /api/auth/logout` - 登出
- `GET /api/auth/me` - 获取当前用户
- `PUT /api/auth/password` - 修改密码

**oauth.py** - OAuth API
- `GET /api/oauth/providers` - 获取提供商列表
- `GET /api/oauth/<provider>/login` - 发起 OAuth 登录
- `GET /api/oauth/<provider>/callback` - OAuth 回调
- `POST /api/oauth/<provider>/connect` - 连接账户
- `DELETE /api/oauth/<provider>/disconnect` - 断开连接
- `GET /api/oauth/connections` - 获取连接列表

#### 4. app/utils/ - 工具函数

**responses.py** - 统一响应格式
- `success_response()` - 成功响应
- `error_response()` - 错误响应
- `unauthorized_response()` - 未授权
- 其他响应函数...

**decorators.py** - 装饰器
- `@login_required` - 登录验证
- `@validate_json()` - JSON 验证
- `@guest_only` - 仅游客访问

### 可选模块

#### app/web/ - Web 演示

提供简单的 HTML 页面演示 API 功能：
- 首页 - 功能介绍
- 注册演示 - 演示注册 API
- 登录演示 - 演示登录 API
- OAuth 演示 - 演示 OAuth 登录
- 用户面板 - 显示用户信息

**特点**:
- 前后端分离（使用 Fetch API）
- 可以随时删除
- 不影响核心功能

## 依赖关系

```
┌─────────────────────────────────────┐
│         Web 演示（可选）             │
│         app/web/                    │
└─────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────┐
│         API 层（RESTful）            │
│    app/blueprints/api/              │
└─────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────┐
│       业务逻辑层                     │
│   AuthManager    OAuthManager       │
│   app/core/      app/oauth/         │
└─────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────┐
│         数据访问层                   │
│    User Model   OAuthConnection     │
│    app/core/models.py               │
└─────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────┐
│           数据库                     │
│         SQLAlchemy                  │
└─────────────────────────────────────┘
```

## 数据流

### 1. 用户注册流程

```
用户提交表单
    ↓
POST /api/auth/register
    ↓
api/auth.py: register()
    ↓
AuthManager.register()
    ↓
创建 User 对象
    ↓
保存到数据库
    ↓
返回 JSON 响应
```

### 2. OAuth 登录流程

```
用户点击 OAuth 按钮
    ↓
GET /api/oauth/github/login
    ↓
生成授权 URL
    ↓
重定向到 GitHub
    ↓
用户授权
    ↓
GitHub 回调 /api/oauth/github/callback
    ↓
OAuthManager.authenticate()
    ↓
获取 access_token
    ↓
获取用户信息
    ↓
创建/更新 User 和 OAuthConnection
    ↓
设置 session
    ↓
重定向到指定页面
```

## 配置文件

### .env

```env
# Flask 配置
FLASK_APP=wsgi.py
FLASK_ENV=development
SECRET_KEY=your-secret-key

# 数据库
DATABASE_URL=sqlite:///data.db

# OAuth 提供商
OAUTH_GITHUB_CLIENT_ID=xxx
OAUTH_GITHUB_CLIENT_SECRET=xxx
OAUTH_GOOGLE_CLIENT_ID=xxx
OAUTH_GOOGLE_CLIENT_SECRET=xxx
```

### requirements.txt

```txt
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Migrate==4.0.5
python-dotenv==1.0.0
requests==2.31.0
Werkzeug==3.0.1
SQLAlchemy==2.0.23
```

## CLI 命令

```bash
# 初始化数据库
flask initdb

# 删除并重新创建数据库
flask initdb --drop

# 查看所有路由
flask routes

# 查看已配置的 OAuth 提供商
flask oauth-providers

# 进入 Flask Shell
flask shell
```

## 特性总结

### ✅ 已实现

1. **核心认证**
   - 用户注册/登录/登出
   - 密码加密存储
   - Session 管理

2. **OAuth 认证**
   - GitHub OAuth
   - Google OAuth
   - 插件化提供商
   - 多账户连接

3. **RESTful API**
   - 统一响应格式
   - 错误处理
   - 装饰器验证

4. **Web 演示**
   - 注册/登录页面
   - OAuth 演示
   - 用户面板

5. **文档**
   - API 文档
   - 设计文档
   - 使用指南

### 🔄 待实现（可选）

1. **测试**
   - 单元测试
   - 集成测试
   - OAuth Mock 测试

2. **扩展功能**
   - 邮件验证
   - 双因素认证
   - 角色权限系统
   - API 限流

3. **更多 OAuth 提供商**
   - Twitter
   - Facebook
   - Microsoft

4. **管理功能**
   - 用户管理
   - OAuth 连接管理
   - 日志查看

## 使用方式

### 1. 作为框架使用

```python
from app import create_app

app = create_app()

# 添加自定义路由
@app.route('/custom')
def custom():
    return {'message': 'Custom route'}
```

### 2. 添加新的 OAuth 提供商

```python
# app/oauth/providers/twitter.py
from .base_provider import BaseOAuthProvider

class TwitterProvider(BaseOAuthProvider):
    # 实现必需的方法
    pass

# app/oauth/providers/__init__.py
AVAILABLE_PROVIDERS = {
    'github': GitHubProvider,
    'google': GoogleProvider,
    'twitter': TwitterProvider,  # 添加
}
```

### 3. 扩展 User 模型

```python
# app/core/models.py
class User(db.Model):
    # 现有字段...
    
    # 添加新字段
    phone = db.Column(db.String(20))
    avatar_url = db.Column(db.String(255))
```

### 4. 添加新的 API 端点

```python
# app/blueprints/api/custom.py
from app.blueprints.api import api_bp

@api_bp.route('/custom/endpoint')
def custom_endpoint():
    return success_response(data={'message': 'Custom'})
```

## 部署

### 开发环境

```bash
flask run
```

### 生产环境

```bash
# 使用 Gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 wsgi:app

# 使用 uWSGI
uwsgi --http :8000 --wsgi-file wsgi.py --callable app
```

## 总结

这是一个精简、高度解耦、易于扩展的 Flask OAuth2 认证框架：

- ✅ **最小化核心** - 只保留认证必需功能
- ✅ **插件化架构** - OAuth 提供商可动态添加
- ✅ **清晰分层** - core、oauth、api 完全解耦
- ✅ **RESTful API** - 统一的 JSON 响应
- ✅ **完整文档** - 代码和使用文档齐全
- ✅ **Web 演示** - 可选的前端演示页面
- ✅ **易于扩展** - 可在此基础上添加更多功能

可以直接使用，也可以作为基础进行定制开发！
