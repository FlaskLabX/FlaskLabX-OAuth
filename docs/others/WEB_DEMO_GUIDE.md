# Web 演示页面使用指南

## 概述

为了方便演示 API 功能，我们创建了 `app/web/` 模块，提供简单的 HTML 页面来展示框架的各项功能。

## 目录结构

```
app/web/
├── __init__.py              # Web 蓝图初始化
├── routes.py                # 路由定义
└── templates/
    └── web/
        ├── base.html        # 基础模板
        ├── index.html       # 首页
        ├── register.html    # 注册演示
        ├── login.html       # 登录演示
        ├── oauth.html       # OAuth 演示
        ├── oauth_success.html  # OAuth 成功页面
        └── dashboard.html   # 用户面板
```

## 可用页面

### 1. 首页 (`/`)

展示框架的核心特性和功能列表。

**访问**: http://localhost:5000/

**内容**:
- 框架特性介绍
- 功能演示入口
- API 端点列表
- 快速开始指南

### 2. 注册演示 (`/demo/register`)

演示如何使用 `POST /api/auth/register` API 注册新用户。

**访问**: http://localhost:5000/demo/register

**功能**:
- 注册表单（邮箱、密码、用户名）
- 实时 API 调用
- 显示请求和响应示例
- JavaScript 代码示例

### 3. 登录演示 (`/demo/login`)

演示如何使用 `POST /api/auth/login` API 登录。

**访问**: http://localhost:5000/demo/login

**功能**:
- 登录表单（邮箱、密码、记住我）
- 实时 API 调用
- 登录成功后自动跳转到用户面板
- 显示 API 调用示例

### 4. OAuth 演示 (`/demo/oauth`)

演示如何使用 OAuth 提供商登录（GitHub、Google）。

**访问**: http://localhost:5000/demo/oauth

**功能**:
- GitHub OAuth 登录按钮
- Google OAuth 登录按钮
- 显示可用的 OAuth 提供商
- OAuth 流程说明
- API 调用示例

### 5. 用户面板 (`/demo/dashboard`)

显示当前登录用户的信息和 OAuth 连接。

**访问**: http://localhost:5000/demo/dashboard

**功能**:
- 显示用户基本信息
- 显示 OAuth 连接列表
- 断开 OAuth 连接
- 登出功能

### 6. OAuth 成功页面 (`/oauth-success`)

OAuth 登录成功后的重定向页面。

**访问**: http://localhost:5000/oauth-success

**功能**:
- 显示登录成功消息
- 自动加载用户信息
- 跳转到用户面板

## 技术实现

### 前后端分离

虽然使用了 HTML 模板，但实际上是前后端分离的架构：

- **后端**: 只提供 RESTful API（`/api/*`）
- **前端**: HTML + JavaScript，通过 Fetch API 调用后端

### JavaScript API 调用

所有页面都使用统一的 `apiCall` 函数：

```javascript
async function apiCall(url, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json',
        },
        credentials: 'include'  // 重要：携带 cookie
    };
    
    if (data) {
        options.body = JSON.stringify(data);
    }
    
    const response = await fetch(url, options);
    return await response.json();
}
```

### Session 管理

使用 Cookie-based Session：

- 登录成功后，服务器设置 session cookie
- 后续请求自动携带 cookie（`credentials: 'include'`）
- 无需手动管理 token

## 使用方法

### 1. 启动应用

```bash
# 确保已配置环境变量
cp .env.example .env

# 初始化数据库
flask initdb

# 运行应用
flask run
```

### 2. 访问演示页面

打开浏览器访问: http://localhost:5000/

### 3. 测试注册和登录

1. 访问 http://localhost:5000/demo/register
2. 填写注册表单
3. 注册成功后自动登录
4. 跳转到用户面板查看信息

### 4. 测试 OAuth 登录

**前提条件**: 需要在 `.env` 中配置 OAuth 提供商

```env
OAUTH_GITHUB_CLIENT_ID=your_client_id
OAUTH_GITHUB_CLIENT_SECRET=your_client_secret
```

**步骤**:
1. 访问 http://localhost:5000/demo/oauth
2. 点击 "使用 GitHub 登录" 或 "使用 Google 登录"
3. 在提供商网站授权
4. 自动回调并登录
5. 跳转到成功页面

## 与纯 API 的区别

### 纯 API 方式

```javascript
// 前端框架（React/Vue）中使用
const response = await fetch('/api/auth/login', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({email, password}),
    credentials: 'include'
});
const data = await response.json();
```

### Web 演示方式

```html
<!-- 使用简单的 HTML + JavaScript -->
<form id="loginForm">
    <input type="email" id="email">
    <input type="password" id="password">
    <button type="submit">登录</button>
</form>

<script>
document.getElementById('loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const result = await apiCall('/api/auth/login', 'POST', {
        email: document.getElementById('email').value,
        password: document.getElementById('password').value
    });
    // 处理结果
});
</script>
```

## 优势

### 1. 快速演示

- 无需搭建前端项目
- 直接在浏览器中测试
- 适合快速原型和演示

### 2. 学习示例

- 展示如何调用 API
- 提供完整的代码示例
- 易于理解和修改

### 3. 测试工具

- 可以作为简单的管理后台
- 方便测试 OAuth 流程
- 查看用户信息和连接

### 4. 独立模块

- 不影响核心框架
- 可以随时删除
- 易于自定义

## 自定义

### 修改样式

编辑 `app/web/templates/web/base.html` 中的 `<style>` 部分。

### 添加新页面

1. 在 `app/web/templates/web/` 创建新模板
2. 在 `app/web/routes.py` 添加路由
3. 在导航栏添加链接

### 使用前端框架

如果你想使用 React/Vue 等前端框架：

1. 删除 `app/web/` 目录
2. 创建独立的前端项目
3. 配置 CORS（如果需要）
4. 前端项目调用 `/api/*` 接口

## 部署建议

### 开发环境

保留 `app/web/` 用于演示和测试。

### 生产环境

**选项 1**: 删除 Web 演示模块

```python
# app/__init__.py
def register_blueprints(app):
    from app.blueprints import api_bp
    app.register_blueprint(api_bp)
    # 不注册 web_bp
```

**选项 2**: 添加访问控制

```python
# app/web/routes.py
from functools import wraps
from flask import abort
import os

def demo_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if os.getenv('FLASK_ENV') != 'development':
            abort(404)
        return f(*args, **kwargs)
    return decorated_function

@web_bp.route('/')
@demo_only
def index():
    return render_template('web/index.html')
```

## 常见问题

### Q: 为什么不使用 Flask-WTF？

A: 为了保持框架精简，我们使用原生 HTML 表单 + JavaScript 验证。

### Q: 可以添加更多页面吗？

A: 可以！在 `app/web/` 中添加新的路由和模板即可。

### Q: 如何集成前端框架？

A: 创建独立的前端项目，调用 `/api/*` 接口，配置 CORS 即可。

### Q: 演示页面会影响性能吗？

A: 不会。Web 模块是独立的，不影响 API 性能。

### Q: 可以用于生产环境吗？

A: 演示页面主要用于开发和测试，生产环境建议使用专业的前端框架。

## 总结

`app/web/` 模块提供了一个简单但完整的前端演示，让你可以：

- ✅ 快速测试 API 功能
- ✅ 学习如何调用 API
- ✅ 演示给其他人看
- ✅ 作为简单的管理后台

同时保持了框架的核心精简，可以随时删除或替换为专业的前端项目。
