# Flask OAuth2 Framework

一个精简、高度解耦、易于扩展的 Flask OAuth2 认证框架。

## 特性

- ✨ **最小化核心** - 只保留认证必需的功能
- 🔌 **插件化架构** - OAuth 提供商作为独立插件，可动态加载
- 📦 **清晰分层** - core（核心）、oauth（OAuth）、api（接口）完全解耦
- 🎯 **标准化接口** - 统一的 API 响应格式和错误处理
- 🚀 **易于扩展** - 添加新的 OAuth 提供商只需继承基类
- 📝 **完整注释** - 每个模块都有详细的文档和注释
- 🧪 **易于测试** - 模块化设计便于单元测试

## 支持的 OAuth 提供商

- GitHub
- Google
- 易于添加更多...

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
FLASK_APP=wsgi.py
FLASK_ENV=development
SECRET_KEY=your-secret-key

# GitHub OAuth（可选）
OAUTH_GITHUB_CLIENT_ID=your_github_client_id
OAUTH_GITHUB_CLIENT_SECRET=your_github_client_secret

# Google OAuth（可选）
OAUTH_GOOGLE_CLIENT_ID=your_google_client_id
OAUTH_GOOGLE_CLIENT_SECRET=your_google_client_secret
```

### 3. 初始化数据库

```bash
flask initdb
```

### 4. 运行应用

```bash
flask run
```

应用将在 `http://localhost:5000` 启动。

## 项目结构

```
flask-oauth2-framework/
├── app/
│   ├── __init__.py              # 应用工厂
│   ├── config.py                # 配置管理
│   ├── extensions.py            # 扩展初始化
│   │
│   ├── core/                    # 核心模块
│   │   ├── __init__.py
│   │   ├── auth.py              # 认证管理器
│   │   └── models.py            # 核心数据模型
│   │
│   ├── oauth/                   # OAuth 模块
│   │   ├── __init__.py
│   │   ├── manager.py           # OAuth 管理器
│   │   └── providers/           # OAuth 提供商插件
│   │       ├── __init__.py
│   │       ├── base_provider.py # 提供商基类
│   │       ├── github.py        # GitHub 提供商
│   │       └── google.py        # Google 提供商
│   │
│   ├── api/                     # API 路由
│   │   ├── __init__.py
│   │   ├── auth.py              # 认证 API
│   │   └── oauth.py             # OAuth API
│   │
│   └── utils/                   # 工具函数
│       ├── __init__.py
│       ├── decorators.py        # 装饰器
│       └── responses.py         # 统一响应格式
│
├── docs/                        # 文档
│   └── API.md                   # API 文档
│
├── .env.example                 # 环境变量模板
├── requirements.txt             # 依赖
├── wsgi.py                      # WSGI 入口
└── README.md                    # 项目说明
```

## API 端点

### 认证 API

- `POST /api/auth/register` - 注册
- `POST /api/auth/login` - 登录
- `POST /api/auth/logout` - 登出
- `GET /api/auth/me` - 获取当前用户信息
- `PUT /api/auth/password` - 修改密码

### OAuth API

- `GET /api/oauth/providers` - 获取可用的 OAuth 提供商
- `GET /api/oauth/<provider>/login` - 发起 OAuth 登录
- `GET /api/oauth/<provider>/callback` - OAuth 回调
- `POST /api/oauth/<provider>/connect` - 连接 OAuth 账户
- `DELETE /api/oauth/<provider>/disconnect` - 断开 OAuth 连接
- `GET /api/oauth/connections` - 获取已连接的 OAuth 账户

详细的 API 文档请查看 [docs/API.md](docs/API.md)

## 使用示例

### 传统登录

```python
import requests

session = requests.Session()

# 注册
response = session.post('http://localhost:5000/api/auth/register', json={
    'email': 'user@example.com',
    'password': 'password123',
    'username': 'username'
})

# 登录
response = session.post('http://localhost:5000/api/auth/login', json={
    'email': 'user@example.com',
    'password': 'password123'
})

# 获取当前用户
response = session.get('http://localhost:5000/api/auth/me')
print(response.json())
```

### OAuth 登录

在浏览器中访问：

```
http://localhost:5000/api/oauth/github/login
```

或使用 JavaScript：

```javascript
function loginWithGitHub() {
    window.location.href = '/api/oauth/github/login?redirect_to=/dashboard';
}
```

## 配置 OAuth 提供商

### GitHub

1. 访问 [GitHub Developer Settings](https://github.com/settings/developers)
2. 创建新的 OAuth App
3. 设置回调 URL: `http://localhost:5000/api/oauth/github/callback`
4. 复制 Client ID 和 Client Secret 到 `.env` 文件

### Google

1. 访问 [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. 创建 OAuth 2.0 客户端 ID
3. 设置授权重定向 URI: `http://localhost:5000/api/oauth/google/callback`
4. 复制 Client ID 和 Client Secret 到 `.env` 文件

## 添加新的 OAuth 提供商

1. 在 `app/oauth/providers/` 创建新文件，例如 `twitter.py`

2. 继承 `BaseOAuthProvider` 并实现必需的方法：

```python
from .base_provider import BaseOAuthProvider

class TwitterProvider(BaseOAuthProvider):
    @property
    def name(self) -> str:
        return 'twitter'
    
    @property
    def authorize_url(self) -> str:
        return 'https://twitter.com/i/oauth2/authorize'
    
    # 实现其他必需的方法...
```

3. 在 `app/oauth/providers/__init__.py` 中注册：

```python
from .twitter import TwitterProvider

AVAILABLE_PROVIDERS = {
    'github': GitHubProvider,
    'google': GoogleProvider,
    'twitter': TwitterProvider,  # 添加新提供商
}
```

4. 在 `.env` 中添加配置：

```env
OAUTH_TWITTER_CLIENT_ID=your_client_id
OAUTH_TWITTER_CLIENT_SECRET=your_client_secret
```

框架会自动发现并加载新的提供商！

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

## 数据模型

### User 模型

```python
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=True)
    password_hash = db.Column(db.String(128), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime)
```

### OAuthConnection 模型

```python
class OAuthConnection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    provider = db.Column(db.String(20))
    provider_user_id = db.Column(db.String(128))
    access_token = db.Column(db.String(512))
    refresh_token = db.Column(db.String(512))
    token_expires_at = db.Column(db.DateTime)
```

## 开发指南

### 运行测试

```bash
# TODO: 添加测试
pytest
```

### 代码风格

项目遵循 PEP 8 代码风格。

### 贡献指南

欢迎提交 Issue 和 Pull Request！

## 部署

### 生产环境配置

1. 设置环境变量：

```env
FLASK_ENV=production
SECRET_KEY=your-very-strong-secret-key
DATABASE_URL=postgresql://user:password@localhost/dbname
```

2. 使用 Gunicorn 运行：

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 wsgi:app
```

3. 配置 Nginx 反向代理

4. 使用 HTTPS（生产环境必需）

## 安全建议

- ✅ 使用强密钥（SECRET_KEY）
- ✅ 生产环境使用 HTTPS
- ✅ 定期更新依赖
- ✅ 不要将 `.env` 文件提交到版本控制
- ✅ 使用环境变量管理敏感信息
- ✅ 定期审查 OAuth 应用权限

## 许可证

MIT License

## 作者

H1S97X

## 更新日志

### v1.0.0 (2024-01-01)

- 初始版本
- 支持 GitHub 和 Google OAuth
- 完整的认证 API
- 插件化架构

---

**注意**: 这是一个框架项目，旨在提供一个清晰、可扩展的 OAuth2 认证基础。你可以在此基础上添加更多功能，如角色权限、邮件验证、双因素认证等。
