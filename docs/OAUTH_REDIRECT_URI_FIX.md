# OAuth Redirect URI 配置修复指南

## 问题描述

当使用 GitHub OAuth 登录时，出现错误：
```
Be careful!
The redirect_uri is not associated with this application.
```

这是因为 GitHub OAuth 应用的 **Authorization callback URL** 没有正确配置。

---

## 解决方案

### 1. 确定你的回调 URL

根据你的应用运行地址，回调 URL 应该是：

**本地开发环境**:
```
http://127.0.0.1:5000/api/oauth/github/callback
```

或者：
```
http://localhost:5000/api/oauth/github/callback
```

**生产环境**:
```
https://yourdomain.com/api/oauth/github/callback
```

---

### 2. 配置 GitHub OAuth 应用

#### 步骤 1: 访问 GitHub OAuth 应用设置

1. 登录 GitHub
2. 访问: https://github.com/settings/developers
3. 点击 "OAuth Apps"
4. 找到你的应用（Client ID: `Ov23ctoHnbS9GqRiihyV`）
5. 点击应用名称进入设置页面

#### 步骤 2: 更新 Authorization callback URL

在 **Authorization callback URL** 字段中，输入：

```
http://127.0.0.1:5000/api/oauth/github/callback
```

**重要提示**:
- GitHub 区分 `localhost` 和 `127.0.0.1`，建议使用 `127.0.0.1`
- 如果你使用 `localhost` 运行应用，则填写 `http://localhost:5000/api/oauth/github/callback`
- 端口号必须匹配（默认是 5000）
- 路径必须是 `/api/oauth/github/callback`

#### 步骤 3: 保存设置

点击 **Update application** 按钮保存。

---

### 3. 配置 Google OAuth 应用（如果使用）

#### 步骤 1: 访问 Google Cloud Console

1. 访问: https://console.cloud.google.com/
2. 选择你的项目
3. 导航到 **APIs & Services** > **Credentials**
4. 找到你的 OAuth 2.0 Client ID

#### 步骤 2: 添加授权的重定向 URI

在 **Authorized redirect URIs** 部分，添加：

```
http://127.0.0.1:5000/api/oauth/google/callback
```

或者：

```
http://localhost:5000/api/oauth/google/callback
```

#### 步骤 3: 保存设置

点击 **Save** 按钮。

---

### 4. 验证配置

#### 方法 1: 检查应用运行地址

运行应用：
```bash
flask run
```

查看输出：
```
* Running on http://127.0.0.1:5000
```

确保回调 URL 中的地址和端口与此匹配。

#### 方法 2: 测试 OAuth 登录

1. 访问: http://127.0.0.1:5000/demo/oauth
2. 点击 "使用 GitHub 登录"
3. 应该能正常跳转到 GitHub 授权页面
4. 授权后应该能正常回调

---

## 常见问题

### Q1: 我应该使用 localhost 还是 127.0.0.1？

**A**: 建议使用 `127.0.0.1`，因为：
- GitHub 和 Google 将它们视为不同的域名
- `127.0.0.1` 更稳定，不受 DNS 影响
- 如果你的应用使用 `localhost` 运行，则回调 URL 也必须使用 `localhost`

### Q2: 可以同时配置多个回调 URL 吗？

**A**: 
- **GitHub**: 只能配置一个回调 URL
- **Google**: 可以配置多个授权的重定向 URI

如果需要支持多个环境，建议：
- 开发环境使用一个 OAuth 应用
- 生产环境使用另一个 OAuth 应用

### Q3: 端口号可以改吗？

**A**: 可以，但需要：
1. 修改 Flask 运行端口: `flask run --port=8000`
2. 更新 OAuth 应用的回调 URL: `http://127.0.0.1:8000/api/oauth/github/callback`

### Q4: 生产环境需要 HTTPS 吗？

**A**: 
- **GitHub**: 生产环境强烈建议使用 HTTPS
- **Google**: 生产环境必须使用 HTTPS（本地开发可以使用 HTTP）

---

## 回调 URL 格式总结

### GitHub OAuth

| 环境 | 回调 URL |
|------|----------|
| 本地开发 (127.0.0.1) | `http://127.0.0.1:5000/api/oauth/github/callback` |
| 本地开发 (localhost) | `http://localhost:5000/api/oauth/github/callback` |
| 生产环境 | `https://yourdomain.com/api/oauth/github/callback` |

### Google OAuth

| 环境 | 回调 URL |
|------|----------|
| 本地开发 (127.0.0.1) | `http://127.0.0.1:5000/api/oauth/google/callback` |
| 本地开发 (localhost) | `http://localhost:5000/api/oauth/google/callback` |
| 生产环境 | `https://yourdomain.com/api/oauth/google/callback` |

---

## 快速检查清单

- [ ] 确认应用运行地址（127.0.0.1 或 localhost）
- [ ] 确认应用运行端口（默认 5000）
- [ ] 在 GitHub OAuth 应用中配置正确的回调 URL
- [ ] 在 Google OAuth 应用中添加正确的重定向 URI
- [ ] 保存 OAuth 应用设置
- [ ] 重启 Flask 应用
- [ ] 测试 OAuth 登录流程

---

## 测试步骤

1. **启动应用**:
   ```bash
   flask run
   ```

2. **访问 OAuth 演示页面**:
   ```
   http://127.0.0.1:5000/demo/oauth
   ```

3. **点击 GitHub 登录按钮**

4. **检查浏览器地址栏**:
   - 应该跳转到 `https://github.com/login/oauth/authorize?...`
   - URL 中应该包含 `redirect_uri=http://127.0.0.1:5000/api/oauth/github/callback`

5. **授权后**:
   - 应该回调到 `http://127.0.0.1:5000/api/oauth/github/callback?code=...`
   - 然后重定向到成功页面

---

## 需要帮助？

如果问题仍然存在，请检查：

1. **Flask 应用日志**: 查看是否有其他错误
2. **浏览器控制台**: 查看网络请求
3. **OAuth 应用状态**: 确认应用未被暂停或限制

---

**最后更新**: 2024-01-XX  
**适用版本**: Flask OAuth2 Framework v2.0.0
