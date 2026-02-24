# Flask OAuth2 项目问题清单

## 代码问题

### 1. User 模型缺少 OAuth 相关字段
**文件**: `app/models/user.py`  
**严重程度**: 高

**问题描述**:
- User 模型中定义了 `db.UniqueConstraint('provider', 'provider_user_id', name='uq_provider_user')` 约束
- 但模型中缺少 `provider` 和 `provider_user_id` 字段
- 这会导致数据库迁移失败或 OAuth 用户无法正确区分

**建议修复**:
```python
provider = db.Column(db.String(20))  # oauth, github, google, twitter
provider_user_id = db.Column(db.String(128))  # 第三方平台的用户ID
```

---

### 2. 密码验证方法名不一致
**文件**: `app/models/user.py` 和 `app/blueprints/auth.py`  
**严重程度**: 高（会导致登录失败）

**问题描述**:
- User 模型中定义的方法是 `validate_password()`
- auth.py 中调用的是 `verify_password()`
- 方法名不匹配会导致 AttributeError

**建议修复**:
统一使用 `verify_password` 或将 auth.py 中的调用改为 `validate_password`

---

### 3. 缺少 OAuthProviderConfig 模型文件
**文件**: `app/__init__.py` 引用但不存在  
**严重程度**: 中

**问题描述**:
- `app/__init__.py` 第 9 行导入了 `from app.models.oauth_provider_config import OAuthProviderConfig`
- 但 `app/models/oauth_provider_config.py` 文件不存在
- 这会导致应用启动失败

**建议修复**:
- 如果不需要该模型，删除导入语句
- 如果需要，创建该模型文件用于动态配置 OAuth 提供商

---

### 4. OAuth 回调中的 access_token 存储问题
**文件**: `app/blueprints/oauth.py`  
**严重程度**: 中

**问题描述**:
- 获取到 access_token 后没有存储到用户记录中
- User 模型中有 `access_token` 字段但未使用
- 无法实现后续的 API 调用或 token 刷新

**建议修复**:
在创建或更新用户时保存 access_token：
```python
user.access_token = access_token
db.session.commit()
```

---

### 5. OAuth 用户无法区分来源
**文件**: `app/blueprints/oauth.py`  
**严重程度**: 中

**问题描述**:
- 仅通过 email 查询用户，无法区分同一邮箱的不同 OAuth 提供商
- 如果用户用 GitHub 注册后又用 Google 登录（相同邮箱），会直接登录而不是创建新关联
- 缺少 provider 信息存储

**建议修复**:
```python
user = User.query.filter_by(email=email, provider=provider_name).first()
if user is None:
    user = User(email=email, nickname=username, provider=provider_name, ...)
```

---

## 依赖和配置问题

### 6. 依赖版本过旧
**文件**: `requirements.txt`  
**严重程度**: 中

**问题描述**:
- Flask 1.1.2（当前最新 3.x）
- Werkzeug 1.0.1（当前最新 3.x）
- 旧版本可能存在安全漏洞和兼容性问题
- Flask-OAuthlib 已不再维护，建议迁移到 Authlib

**建议修复**:
考虑升级到：
- Flask 3.x
- Authlib（替代 Flask-OAuthlib）
- 其他依赖的最新稳定版本

---

### 7. 环境变量中包含敏感信息
**文件**: `.env`  
**严重程度**: 高（安全问题）

**问题描述**:
- `.env` 文件包含真实的 OAuth 客户端密钥
- 该文件已被提交到版本控制（根据项目结构推测）
- 存在密钥泄露风险

**建议修复**:
1. 将 `.env` 添加到 `.gitignore`
2. 创建 `.env.example` 作为模板
3. 立即在 GitHub/Google/Twitter 开发者控制台重置密钥
4. 使用环境变量或密钥管理服务

---

### 8. 缺少数据库配置灵活性
**文件**: `app/config.py`  
**严重程度**: 低

**问题描述**:
- 配置中只支持 SQLite
- README 中提到 MySQL 配置但 config.py 中未实现
- 生产环境可能需要 PostgreSQL 或 MySQL

**建议修复**:
添加数据库 URI 的环境变量配置：
```python
SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 
    prefix + os.path.join(basedir, 'data.db'))
```

---

## 功能缺失

### 9. 缺少 OAuth 用户账户关联功能
**严重程度**: 中

**问题描述**:
- 用户无法将多个 OAuth 账户关联到同一个账户
- 无法将 OAuth 账户与传统邮箱账户关联
- 用户体验不完整

**建议实现**:
创建 `oauth_connections` 表，支持一个用户关联多个 OAuth 提供商

---

### 10. 缺少 OAuth token 刷新机制
**严重程度**: 低

**问题描述**:
- access_token 有过期时间
- 没有实现 refresh_token 的存储和刷新逻辑
- 长期 API 调用会失败

**建议实现**:
- 存储 refresh_token
- 实现 token 过期检测和自动刷新

---

## 测试问题

### 11. OAuth 测试覆盖不足
**文件**: `tests/` 目录  
**严重程度**: 低

**问题描述**:
- 缺少 OAuth 流程的集成测试
- 无法验证 OAuth 回调处理的正确性

**建议补充**:
- Mock OAuth 提供商响应的单元测试
- OAuth 流程的端到端测试

---

## 优先级建议

**立即修复**（阻塞性问题）:
1. 问题 #2 - 密码验证方法名不一致
2. 问题 #3 - 缺少 OAuthProviderConfig 导入
3. 问题 #7 - 敏感信息泄露

**高优先级**:
1. 问题 #1 - User 模型缺少字段
2. 问题 #5 - OAuth 用户区分问题

**中优先级**:
1. 问题 #4 - access_token 存储
2. 问题 #6 - 依赖升级
3. 问题 #9 - 账户关联功能

**低优先级**:
1. 问题 #8 - 数据库配置
2. 问题 #10 - Token 刷新
3. 问题 #11 - 测试覆盖

---

**生成时间**: 2026-02-24  
**项目版本**: 当前开发版本
