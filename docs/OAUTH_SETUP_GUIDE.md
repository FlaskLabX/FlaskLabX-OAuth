# OAuth2 配置指南

## 概述

本指南将帮助你配置 GitHub 和 Google OAuth2 认证。

## 前提条件

- 有 GitHub 账户
- 有 Google 账户
- 应用已经在本地运行（`flask run`）

---

## 1. GitHub OAuth 配置

### 步骤 1: 创建 GitHub OAuth App

1. 访问 [GitHub Developer Settings](https://github.com/settings/developers)
2. 点击 "OAuth Apps"
3. 点击 "New OAuth App"

### 步骤 2: 填写应用信息

```
Application name: Flask OAuth2 Framework (或你的应用名称)
Homepage URL: http://localhost:5000
Application description: Flask OAuth2 认证演示
Authorization callback URL: http://localhost:5000/api/oauth/github/callback
```

**重要**: 回调 URL 必须精确匹配！

### 步骤 3: 获取凭据

创建成功后，你会看到：
- **Client ID**: 类似 `Ov23ctoHnbS9GqRiihyV`
- **Client Secret**: 点击 "Generate a new client secret" 生成

**⚠️ 重要**: Client Secret 只显示一次，请立即保存！

### 步骤 4: 配置环境变量

在 `.env` 文件中添加：

```env
OAUTH_GITHUB_CLIENT_ID=你的_Client_ID
OAUTH_GITHUB_CLIENT_SECRET=你的_Client_Secret
```

---

## 2. Google OAuth 配置

### 步骤 1: 创建 Google Cloud 项目

1. 访问 [Google Cloud Console](https://console.cloud.google.com/)
2. 点击顶部的项目下拉菜单
3. 点击 "新建项目"
4. 输入项目名称（如 "Flask OAuth2"）
5. 点击 "创建"

### 步骤 2: 启用 Google+ API

1. 在左侧菜单选择 "API 和服务" > "库"
2. 搜索 "Google+ API"
3. 点击并启用

### 步骤 3: 配置 OAuth 同意屏幕

1. 在左侧菜单选择 "API 和服务" > "OAuth 同意屏幕"
2. 选择 "外部"（External）
3. 点击 "创建"

填写信息：
```
应用名称: Flask OAuth2 Framework
用户支持电子邮件: 你的邮箱
应用首页: http://localhost:5000
授权网域: localhost
开发者联系信息: 你的邮箱
```

4. 点击 "保存并继续"
5. 在 "范围" 页面，点击 "添加或移除范围"
6. 选择以下范围：
   - `.../auth/userinfo.email`
   - `.../auth/userinfo.profile`
   - `openid`
7. 点击 "更新" 和 "保存并继续"
8. 在 "测试用户" 页面，添加你的 Google 账户邮箱
9. 点击 "保存并继续"

### 步骤 4: 创建 OAuth 客户端 ID

1. 在左侧菜单选择 "API 和服务" > "凭据"
2. 点击 "创建凭据" > "OAuth 客户端 ID"
3. 选择应用类型: "Web 应用"

填写信息：
```
名称: Flask OAuth2 Web Client
已获授权的 JavaScript 来源:
  - http://localhost:5000
已获授权的重定向 URI:
  - http://localhost:5000/api/oauth/google/callback
```

4. 点击 "创建"

### 步骤 5: 获取凭据

创建成功后，你会看到：
- **客户端 ID**: 类似 `123456789-abcdefg.apps.googleusercontent.com`
- **客户端密钥**: 类似 `GOCSPX-xxxxxxxxxxxxx`

### 步骤 6: 配置环境变量

在 `.env` 文件中添加：

```env
OAUTH_GOOGLE_CLIENT_ID=你的_客户端_ID
OAUTH_GOOGLE_CLIENT_SECRET=你的_客户端密钥
```

---

## 3. 完整的 .env 配置示例

```env
# Flask 配置
FLASK_APP=wsgi.py
FLASK_ENV=development
SECRET_KEY=your-very-secret-key-change-this

# 数据库配置
DATABASE_URL=sqlite:///data.db

# GitHub OAuth
OAUTH_GITHUB_CLIENT_ID=Ov23ctoHnbS9GqRiihyV
OAUTH_GITHUB_CLIENT_SECRET=your_github_client_secret_here

# Google OAuth
OAUTH_GOOGLE_CLIENT_ID=123456789-abcdefg.apps.googleusercontent.com
OAUTH_GOOGLE_CLIENT_SECRET=GOCSPX-your_google_client_secret_here
```

---

## 4. 验证配置

### 步骤 1: 重启应用

```bash
# 停止当前运行的应用（Ctrl+C）
# 重新启动
flask run
```

### 步骤 2: 检查 OAuth 提供商

```bash
flask oauth-providers
```

应该看到：
```
已配置的 OAuth 提供商：
  - github
  - google
共 2 个提供商
```

### 步骤 3: 测试 OAuth 登录

1. 访问 http://localhost:5000/demo/oauth
2. 点击 "使用 GitHub 登录" 或 "使用 Google 登录"
3. 在提供商网站授权
4. 应该自动回调并登录成功

---

## 5. 回调 URL 配置

### 开发环境

```
GitHub: http://localhost:5000/api/oauth/github/callback
Google: http://localhost:5000/api/oauth/google/callback
```

### 生产环境

假设你的域名是 `example.com`：

```
GitHub: https://example.com/api/oauth/github/callback
Google: https://example.com/api/oauth/google/callback
```

**⚠️ 重要**: 
- 生产环境必须使用 HTTPS
- 回调 URL 必须在 OAuth 应用设置中配置
- 每个环境需要单独配置

---

## 6. 测试 OAuth 流程

### 使用 Web 演示

1. 访问 http://localhost:5000/demo/oauth
2. 点击 OAuth 登录按钮
3. 在提供商网站授权
4. 查看是否成功登录

### 使用 API

```bash
# 1. 获取可用提供商
curl http://localhost:5000/api/oauth/providers

# 2. 发起 OAuth 登录（在浏览器中访问）
http://localhost:5000/api/oauth/github/login?redirect_to=/demo/dashboard

# 3. 授权后会自动回调并登录
```

---

## 7. 常见问题

### Q1: 回调 URL 不匹配

**错误**: `redirect_uri_mismatch`

**解决**:
1. 检查 OAuth 应用设置中的回调 URL
2. 确保 URL 完全匹配（包括协议、域名、端口、路径）
3. 不要有多余的斜杠

### Q2: Client Secret 无效

**错误**: `invalid_client`

**解决**:
1. 检查 `.env` 文件中的 Client Secret
2. 确保没有多余的空格或换行
3. 重新生成 Client Secret

### Q3: 无法获取用户邮箱

**错误**: `无法获取用户邮箱`

**解决**:
- **GitHub**: 确保在 GitHub 设置中将邮箱设为公开
- **Google**: 确保请求了 `email` 权限范围

### Q4: Google OAuth 显示 "应用未验证"

**说明**: 这是正常的，因为应用处于测试模式

**解决**:
1. 点击 "高级"
2. 点击 "转到 [应用名称]（不安全）"
3. 或者在 OAuth 同意屏幕中添加测试用户

### Q5: 端口冲突

**错误**: 应用运行在不同端口

**解决**:
1. 确保应用运行在 5000 端口
2. 或者更新 OAuth 应用的回调 URL

---

## 8. 安全建议

### ⚠️ 重要安全提示

1. **不要提交 .env 文件到版本控制**
   ```bash
   # 确保 .gitignore 包含
   .env
   ```

2. **使用强密钥**
   ```bash
   # 生成随机密钥
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

3. **定期轮换密钥**
   - 每 3-6 个月更换一次
   - 如果怀疑泄露，立即更换

4. **限制 OAuth 权限范围**
   - 只请求必需的权限
   - GitHub: `user:email`, `read:user`
   - Google: `openid`, `email`, `profile`

5. **生产环境使用 HTTPS**
   - 必须使用 HTTPS
   - 配置 SSL 证书

---

## 9. 生产环境配置

### 创建生产环境 OAuth 应用

1. **GitHub**: 创建新的 OAuth App，使用生产域名
2. **Google**: 在同一项目中添加生产回调 URL

### 环境变量管理

```bash
# 开发环境
.env

# 生产环境
.env.production
```

或使用环境变量管理服务：
- AWS Secrets Manager
- Google Secret Manager
- HashiCorp Vault

---

## 10. 调试技巧

### 启用调试日志

在 `app/oauth/manager.py` 中添加日志：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 检查 OAuth 流程

1. **授权 URL**: 检查生成的授权 URL 是否正确
2. **回调参数**: 检查回调时的 `code` 和 `state` 参数
3. **Token 交换**: 检查 access_token 是否成功获取
4. **用户信息**: 检查用户信息是否正确返回

### 使用浏览器开发者工具

1. 打开开发者工具（F12）
2. 切换到 "Network" 标签
3. 观察 OAuth 请求和响应

---

## 11. 快速配置脚本

创建 `setup_oauth.sh`:

```bash
#!/bin/bash

echo "OAuth2 配置助手"
echo "==============="

# GitHub
echo ""
echo "GitHub OAuth 配置:"
echo "1. 访问: https://github.com/settings/developers"
echo "2. 创建 OAuth App"
echo "3. 回调 URL: http://localhost:5000/api/oauth/github/callback"
echo ""
read -p "输入 GitHub Client ID: " github_id
read -p "输入 GitHub Client Secret: " github_secret

# Google
echo ""
echo "Google OAuth 配置:"
echo "1. 访问: https://console.cloud.google.com/"
echo "2. 创建 OAuth 客户端 ID"
echo "3. 回调 URL: http://localhost:5000/api/oauth/google/callback"
echo ""
read -p "输入 Google Client ID: " google_id
read -p "输入 Google Client Secret: " google_secret

# 生成 .env
cat > .env << EOF
# Flask 配置
FLASK_APP=wsgi.py
FLASK_ENV=development
SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")

# 数据库
DATABASE_URL=sqlite:///data.db

# GitHub OAuth
OAUTH_GITHUB_CLIENT_ID=$github_id
OAUTH_GITHUB_CLIENT_SECRET=$github_secret

# Google OAuth
OAUTH_GOOGLE_CLIENT_ID=$google_id
OAUTH_GOOGLE_CLIENT_SECRET=$google_secret
EOF

echo ""
echo "✅ .env 文件已创建！"
echo "运行 'flask run' 启动应用"
```

使用方法：
```bash
chmod +x setup_oauth.sh
./setup_oauth.sh
```

---

## 12. 总结

### 配置清单

- [ ] 创建 GitHub OAuth App
- [ ] 获取 GitHub Client ID 和 Secret
- [ ] 创建 Google Cloud 项目
- [ ] 配置 OAuth 同意屏幕
- [ ] 创建 Google OAuth 客户端 ID
- [ ] 获取 Google Client ID 和 Secret
- [ ] 配置 .env 文件
- [ ] 重启应用
- [ ] 验证 OAuth 提供商
- [ ] 测试 OAuth 登录

### 验证成功

如果配置成功，你应该能够：
- ✅ 看到 2 个 OAuth 提供商
- ✅ 点击 OAuth 登录按钮
- ✅ 在提供商网站授权
- ✅ 自动回调并登录
- ✅ 查看用户信息

---

## 需要帮助？

- 查看 [API 文档](API.md)
- 查看 [Web 演示指南](WEB_DEMO_GUIDE.md)
- 提交 Issue: https://github.com/yourusername/flask-oauth2-framework/issues

---

**配置完成后，记得重启应用！**

```bash
flask run
```

然后访问 http://localhost:5000/demo/oauth 测试 OAuth 登录。
