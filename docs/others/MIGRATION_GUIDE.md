# 迁移指南

## 从旧架构到新架构的迁移

本文档说明如何从旧的项目结构迁移到新的精简框架。

## 主要变化

### 1. 目录结构变化

**旧结构**:
```
app/
├── blueprints/
│   ├── auth.py
│   ├── oauth.py
│   ├── main.py
│   └── user.py
├── models/
│   ├── user.py
│   ├── role.py
│   └── message.py
├── forms/
└── templates/
```

**新结构**:
```
app/
├── core/              # 核心认证模块
│   ├── auth.py
│   └── models.py
├── oauth/             # OAuth 模块
│   ├── manager.py
│   └── providers/
├── api/               # RESTful API
│   ├── auth.py
│   └── oauth.py
└── utils/             # 工具函数
```

### 2. 移除的模块

以下模块已从核心框架中移除（可作为扩展添加）：

- ❌ `app/models/role.py` - 角色权限系统
- ❌ `app/models/message.py` - 消息功能
- ❌ `app/forms/` - WTForms 表单
- ❌ `app/templates/` - Jinja2 模板
- ❌ `app/blueprints/main.py` - 主页路由
- ❌ `app/blueprints/user.py` - 用户管理页面

### 3. 依赖变化

**移除的依赖**:
- Flask-Login
- Flask-WTF
- Flask-OAuthlib
- Flask-Moment
- Flask-Whooshee
- Flask-Mail
- Flask-Avatars
- Bootstrap-Flask

**保留的依赖**:
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- python-dotenv
- requests

### 4. 数据模型变化

#### User 模型

**旧模型** (`app/models/user.py`):
```python
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True)
    email = db.Column(db.String(254), unique=True)
    password_hash = db.Column(db.String(128))
    nickname = db.Column(db.String(30))
    website = db.Column(db.String(255))
    bio = db.Column(db.String(120))
    location = db.Column(db.String(50))
    member_since = db.Column(db.DateTime)
    messages = db.relationship('Message', ...)
    access_token = db.Column(db.String(128))
    github = db.Column(db.String(255))
    confirmed = db.Column(db.Boolean)
    locked = db.Column(db.Boolean)
    active = db.Column(db.Boolean)
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'))
    role = db.relationship('Role', ...)
```

**新模型** (`app/core/models.py`):
```python
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=True)
    password_hash = db.Column(db.String(128), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    oauth_connections = db.relationship('OAuthConnection', ...)
```

**变化说明**:
- ✅ 移除了 `nickname`, `website`, `bio`, `location` 等扩展字段
- ✅ 移除了 `role_id` 和角色关系
- ✅ 移除了 `messages` 关系
- ✅ 添加了 `oauth_connections` 关系
- ✅ 简化为核心认证字段

#### 新增 OAuthConnection 模型

```python
class OAuthConnection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    provider = db.Column(db.String(20))
    provider_user_id = db.Column(db.String(128))
    access_token = db.Column(db.String(512))
    refresh_token = db.Column(db.String(512))
    token_expires_at = db.Column(db.DateTime)
    profile_data = db.Column(db.Text)
    created_at = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime)
```

### 5. 认证方式变化

**旧方式** (Flask-Login):
```python
from flask_login import login_user, logout_user, current_user

@app.route('/login', methods=['POST'])
def login():
    user = User.query.filter_by(email=email).first()
    if user and user.verify_password(password):
        login_user(user)
        return redirect(url_for('main.home'))
```

**新方式** (Session + 装饰器):
```python
from flask import session, g
from app.utils import login_required

@app.route('/api/auth/login', methods=['POST'])
def login():
    user, error = AuthManager.authenticate(email, password)
    if user:
        session['user_id'] = user.id
        return success_response(data={'user': user.to_dict()})

@app.route('/api/protected')
@login_required
def protected():
    user = g.current_user
    return success_response(data={'user_id': user.id})
```

### 6. OAuth 实现变化

**旧方式** (Flask-OAuthlib):
```python
from flask_oauthlib.client import OAuth

oauth = OAuth()
github = oauth.remote_app(
    name='github',
    consumer_key=os.getenv('GITHUB_CLIENT_ID'),
    consumer_secret=os.getenv('GITHUB_CLIENT_SECRET'),
    ...
)

@app.route('/auth/login/github')
def oauth_login():
    return github.authorize(callback=url_for('oauth_callback', _external=True))
```

**新方式** (插件化):
```python
from app.oauth import OAuthManager

oauth_manager = OAuthManager()

@app.route('/api/oauth/<provider>/login')
def oauth_login(provider):
    provider_instance = oauth_manager.get_provider(provider)
    authorize_url = provider_instance.get_authorize_url(redirect_uri, state)
    return redirect(authorize_url)
```

### 7. API 响应格式变化

**旧方式** (模板渲染):
```python
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # 处理登录
        return redirect(url_for('main.home'))
    return render_template('auth/login.html')
```

**新方式** (JSON API):
```python
@app.route('/api/auth/login', methods=['POST'])
def login():
    user, error = AuthManager.authenticate(email, password)
    if error:
        return error_response(error, code=401)
    return success_response(data={'user': user.to_dict()})
```

## 迁移步骤

### 步骤 1: 备份数据

```bash
# 导出现有数据
flask shell
>>> from app.models import User
>>> users = User.query.all()
>>> # 保存用户数据
```

### 步骤 2: 安装新依赖

```bash
pip install -r requirements.txt
```

### 步骤 3: 更新环境变量

将 `.env` 文件更新为新格式：

```env
# 旧格式
GITHUB_CLIENT_ID=xxx
GITHUB_CLIENT_SECRET=xxx

# 新格式
OAUTH_GITHUB_CLIENT_ID=xxx
OAUTH_GITHUB_CLIENT_SECRET=xxx
```

### 步骤 4: 迁移数据库

```bash
# 删除旧的迁移文件
rm -rf migrations/

# 初始化新的迁移
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 步骤 5: 迁移用户数据

创建迁移脚本 `migrate_users.py`:

```python
from app import create_app, db
from app.core.models import User, OAuthConnection
# 从旧数据库导入用户数据并转换

app = create_app()
with app.app_context():
    # 迁移逻辑
    pass
```

### 步骤 6: 更新前端代码

将前端从模板渲染改为 API 调用：

```javascript
// 旧方式：表单提交
<form method="POST" action="/auth/login">
    <input name="email" />
    <input name="password" />
    <button type="submit">登录</button>
</form>

// 新方式：API 调用
async function login(email, password) {
    const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({email, password}),
        credentials: 'include'
    });
    return response.json();
}
```

## 保留旧功能的方法

如果你需要保留某些旧功能，可以作为扩展添加：

### 添加角色权限系统

在 `app/extensions/` 创建 `roles.py`:

```python
from app.extensions import db

class Role(db.Model):
    # 角色模型
    pass

class Permission(db.Model):
    # 权限模型
    pass
```

### 添加消息功能

在 `app/extensions/` 创建 `messages.py`:

```python
from app.extensions import db

class Message(db.Model):
    # 消息模型
    pass
```

### 添加模板渲染

创建 `app/web/` 目录用于传统的模板渲染：

```python
from flask import Blueprint, render_template

web_bp = Blueprint('web', __name__)

@web_bp.route('/')
def index():
    return render_template('index.html')
```

## 常见问题

### Q: 如何保留 Flask-Login？

A: 可以在 `app/extensions.py` 中添加：

```python
from flask_login import LoginManager

login_manager = LoginManager()

@login_manager.user_loader
def load_user(user_id):
    from app.core.models import User
    return User.query.get(int(user_id))
```

### Q: 如何添加邮件功能？

A: 安装 Flask-Mail 并在 `app/extensions/` 中配置。

### Q: 数据库迁移失败怎么办？

A: 可以手动创建表或使用 `flask initdb --drop` 重新初始化。

## 总结

新架构的优势：

- ✅ 更清晰的模块划分
- ✅ 更少的依赖
- ✅ 更易于测试
- ✅ 更易于扩展
- ✅ RESTful API 设计
- ✅ 插件化 OAuth 提供商

如有问题，请参考 [API 文档](docs/API.md) 或提交 Issue。
