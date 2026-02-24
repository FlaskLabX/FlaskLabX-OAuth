# API 文档

## 概述

本框架提供 RESTful API 接口，所有响应均为 JSON 格式。

### 响应格式

所有 API 响应遵循统一格式：

```json
{
    "success": true,
    "data": {},
    "message": "操作成功",
    "code": 200
}
```

### 错误响应

```json
{
    "success": false,
    "data": null,
    "message": "错误信息",
    "code": 400
}
```

### 认证方式

使用 Session Cookie 进行认证。登录成功后，服务器会设置 session cookie，后续请求会自动携带。

---

## 认证 API

### 注册

**端点**: `POST /api/auth/register`

**请求体**:
```json
{
    "email": "user@example.com",
    "password": "password123",
    "username": "username"  // 可选
}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "user": {
            "id": 1,
            "email": "user@example.com",
            "username": "username",
            "created_at": "2024-01-01T00:00:00",
            "is_active": true,
            "has_password": true
        }
    },
    "message": "注册成功",
    "code": 201
}
```

**错误响应**:
- `400`: 邮箱格式不正确 / 密码长度不足
- `400`: 邮箱已被注册 / 用户名已被使用

---

### 登录

**端点**: `POST /api/auth/login`

**请求体**:
```json
{
    "email": "user@example.com",
    "password": "password123",
    "remember": true  // 可选，是否记住登录
}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "user": {
            "id": 1,
            "email": "user@example.com",
            "username": "username",
            "created_at": "2024-01-01T00:00:00",
            "last_login": "2024-01-01T12:00:00",
            "is_active": true,
            "has_password": true
        }
    },
    "message": "登录成功",
    "code": 200
}
```

**错误响应**:
- `401`: 邮箱或密码错误
- `401`: 账户已被禁用
- `401`: 该账户使用第三方登录

---

### 登出

**端点**: `POST /api/auth/logout`

**需要认证**: 是

**响应**:
```json
{
    "success": true,
    "data": null,
    "message": "登出成功",
    "code": 200
}
```

---

### 获取当前用户信息

**端点**: `GET /api/auth/me`

**需要认证**: 是

**响应**:
```json
{
    "success": true,
    "data": {
        "user": {
            "id": 1,
            "email": "user@example.com",
            "username": "username",
            "created_at": "2024-01-01T00:00:00",
            "last_login": "2024-01-01T12:00:00",
            "is_active": true,
            "has_password": true,
            "oauth_connections": [
                {
                    "id": 1,
                    "provider": "github",
                    "provider_user_id": "123456",
                    "created_at": "2024-01-01T00:00:00",
                    "is_token_expired": false
                }
            ]
        }
    },
    "message": "获取成功",
    "code": 200
}
```

---

### 修改密码

**端点**: `PUT /api/auth/password`

**需要认证**: 是

**请求体**:
```json
{
    "old_password": "old123",
    "new_password": "new123"
}
```

**响应**:
```json
{
    "success": true,
    "data": null,
    "message": "密码修改成功",
    "code": 200
}
```

**错误响应**:
- `400`: 原密码错误
- `400`: 新密码长度不足

---

## OAuth API

### 获取可用的 OAuth 提供商

**端点**: `GET /api/oauth/providers`

**响应**:
```json
{
    "success": true,
    "data": {
        "providers": ["github", "google"]
    },
    "message": "获取成功",
    "code": 200
}
```

---

### 发起 OAuth 登录

**端点**: `GET /api/oauth/<provider>/login`

**参数**:
- `provider`: 提供商名称（github, google 等）

**查询参数**:
- `redirect_to`: 登录成功后的重定向 URL（可选）

**行为**: 重定向到 OAuth 提供商的授权页面

**示例**:
```
GET /api/oauth/github/login?redirect_to=/dashboard
```

---

### OAuth 回调

**端点**: `GET /api/oauth/<provider>/callback`

**参数**:
- `provider`: 提供商名称

**查询参数**:
- `code`: 授权码（由 OAuth 提供商返回）
- `state`: 状态参数（由 OAuth 提供商返回）

**行为**: 
1. 验证授权码
2. 获取用户信息
3. 创建或登录用户
4. 重定向到指定页面

**注意**: 此端点由 OAuth 提供商回调，不需要手动调用

---

### 连接 OAuth 账户

**端点**: `POST /api/oauth/<provider>/connect`

**需要认证**: 是

**参数**:
- `provider`: 提供商名称

**请求体**:
```json
{
    "code": "authorization_code",
    "redirect_uri": "http://localhost:5000/api/oauth/github/callback"
}
```

**响应**:
```json
{
    "success": true,
    "data": null,
    "message": "github 账户连接成功",
    "code": 200
}
```

**错误响应**:
- `400`: 该 OAuth 账户已被其他用户绑定
- `404`: OAuth 提供商不可用

---

### 断开 OAuth 连接

**端点**: `DELETE /api/oauth/<provider>/disconnect`

**需要认证**: 是

**参数**:
- `provider`: 提供商名称

**响应**:
```json
{
    "success": true,
    "data": null,
    "message": "github 账户已断开",
    "code": 200
}
```

**错误响应**:
- `400`: 未找到该 OAuth 连接
- `400`: 这是您唯一的登录方式，无法断开

---

### 获取 OAuth 连接列表

**端点**: `GET /api/oauth/connections`

**需要认证**: 是

**响应**:
```json
{
    "success": true,
    "data": {
        "connections": [
            {
                "id": 1,
                "provider": "github",
                "provider_user_id": "123456",
                "created_at": "2024-01-01T00:00:00",
                "is_token_expired": false
            },
            {
                "id": 2,
                "provider": "google",
                "provider_user_id": "789012",
                "created_at": "2024-01-02T00:00:00",
                "is_token_expired": false
            }
        ]
    },
    "message": "获取成功",
    "code": 200
}
```

---

## 错误码说明

| 状态码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 401 | 未授权（未登录或登录已过期） |
| 403 | 禁止访问 |
| 404 | 资源不存在 |
| 422 | 数据验证失败 |
| 500 | 服务器内部错误 |

---

## 使用示例

### JavaScript (Fetch API)

```javascript
// 注册
async function register(email, password, username) {
    const response = await fetch('/api/auth/register', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password, username }),
        credentials: 'include'  // 重要：携带 cookie
    });
    
    const data = await response.json();
    return data;
}

// 登录
async function login(email, password) {
    const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
        credentials: 'include'
    });
    
    const data = await response.json();
    return data;
}

// 获取当前用户
async function getCurrentUser() {
    const response = await fetch('/api/auth/me', {
        credentials: 'include'
    });
    
    const data = await response.json();
    return data;
}

// OAuth 登录
function oauthLogin(provider) {
    window.location.href = `/api/oauth/${provider}/login?redirect_to=/dashboard`;
}
```

### Python (requests)

```python
import requests

# 创建 session 以保持 cookie
session = requests.Session()

# 注册
response = session.post('http://localhost:5000/api/auth/register', json={
    'email': 'user@example.com',
    'password': 'password123',
    'username': 'username'
})
data = response.json()

# 登录
response = session.post('http://localhost:5000/api/auth/login', json={
    'email': 'user@example.com',
    'password': 'password123'
})
data = response.json()

# 获取当前用户
response = session.get('http://localhost:5000/api/auth/me')
data = response.json()
```

### cURL

```bash
# 注册
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password123","username":"username"}' \
  -c cookies.txt

# 登录
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password123"}' \
  -c cookies.txt

# 获取当前用户（使用保存的 cookie）
curl -X GET http://localhost:5000/api/auth/me \
  -b cookies.txt

# 登出
curl -X POST http://localhost:5000/api/auth/logout \
  -b cookies.txt
```
