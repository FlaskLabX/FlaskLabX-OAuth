# 测试文档

## 概述

本项目使用 Pytest 进行测试，测试覆盖了核心认证、OAuth、API 和 CLI 命令。

## 测试结构

```
tests/
├── conftest.py              # Pytest 配置和 fixtures
├── test_core_auth.py        # 核心认证测试
├── test_models.py           # 数据模型测试
├── test_api_auth.py         # 认证 API 测试
├── test_api_oauth.py        # OAuth API 测试
└── test_cli.py              # CLI 命令测试
```

## 运行测试

### 运行所有测试

```bash
pytest
```

### 运行特定测试文件

```bash
pytest tests/test_core_auth.py
```

### 运行特定测试类

```bash
pytest tests/test_core_auth.py::TestAuthManager
```

### 运行特定测试函数

```bash
pytest tests/test_core_auth.py::TestAuthManager::test_register_success
```

### 显示详细输出

```bash
pytest -v
```

### 显示打印输出

```bash
pytest -s
```

### 生成覆盖率报告

```bash
pytest --cov=app --cov-report=html
```

然后打开 `htmlcov/index.html` 查看详细报告。

## Fixtures

### app
创建测试应用实例，自动创建和清理数据库。

```python
def test_something(app):
    with app.app_context():
        # 测试代码
        pass
```

### client
创建测试客户端，用于测试 API 端点。

```python
def test_api(client):
    response = client.get('/api/auth/me')
    assert response.status_code == 401
```

### runner
创建 CLI 测试运行器，用于测试命令行命令。

```python
def test_cli(runner):
    result = runner.invoke(args=['initdb'])
    assert result.exit_code == 0
```

### test_user
创建一个测试用户（有密码）。

```python
def test_with_user(test_user):
    assert test_user.email == 'test@example.com'
    assert test_user.verify_password('password123')
```

### oauth_user
创建一个 OAuth 用户（无密码，有 GitHub 连接）。

```python
def test_with_oauth_user(oauth_user):
    assert oauth_user.email == 'oauth@example.com'
    assert not oauth_user.has_password()
```

### authenticated_client
创建已认证的客户端（已登录 test_user）。

```python
def test_protected_route(authenticated_client):
    response = authenticated_client.get('/api/auth/me')
    assert response.status_code == 200
```

## 测试覆盖

### 核心认证 (test_core_auth.py)

测试 `AuthManager` 的所有方法：
- ✅ 用户注册（成功、失败场景）
- ✅ 用户认证（成功、失败场景）
- ✅ 获取用户
- ✅ 修改密码
- ✅ 激活/停用用户

### 数据模型 (test_models.py)

测试 `User` 和 `OAuthConnection` 模型：
- ✅ 创建用户
- ✅ 密码设置和验证
- ✅ 最后登录时间
- ✅ 转换为字典
- ✅ OAuth 连接管理
- ✅ Token 过期检测

### 认证 API (test_api_auth.py)

测试 `/api/auth/*` 端点：
- ✅ POST /api/auth/register
- ✅ POST /api/auth/login
- ✅ POST /api/auth/logout
- ✅ GET /api/auth/me
- ✅ PUT /api/auth/password

### OAuth API (test_api_oauth.py)

测试 `/api/oauth/*` 端点：
- ✅ GET /api/oauth/providers
- ✅ GET /api/oauth/<provider>/login
- ✅ GET /api/oauth/connections
- ✅ DELETE /api/oauth/<provider>/disconnect

### CLI 命令 (test_cli.py)

测试 Flask CLI 命令：
- ✅ flask initdb
- ✅ flask initdb --drop
- ✅ flask routes
- ✅ flask oauth-providers

## 编写新测试

### 1. 单元测试

测试单个函数或方法：

```python
def test_function_name(app):
    """测试描述"""
    # Arrange - 准备测试数据
    user = User(email='test@example.com')
    
    # Act - 执行操作
    user.set_password('password123')
    
    # Assert - 验证结果
    assert user.has_password()
    assert user.verify_password('password123')
```

### 2. API 测试

测试 API 端点：

```python
def test_api_endpoint(client):
    """测试 API 端点"""
    response = client.post('/api/auth/register', json={
        'email': 'new@example.com',
        'password': 'password123'
    })
    
    data = json.loads(response.data)
    
    assert response.status_code == 201
    assert data['success'] is True
```

### 3. 集成测试

测试多个组件的交互：

```python
def test_full_flow(client):
    """测试完整流程"""
    # 注册
    response = client.post('/api/auth/register', json={
        'email': 'new@example.com',
        'password': 'password123'
    })
    assert response.status_code == 201
    
    # 登录
    response = client.post('/api/auth/login', json={
        'email': 'new@example.com',
        'password': 'password123'
    })
    assert response.status_code == 200
    
    # 获取用户信息
    response = client.get('/api/auth/me')
    assert response.status_code == 200
```

## 测试最佳实践

### 1. 使用描述性的测试名称

```python
# 好
def test_register_with_duplicate_email_returns_error():
    pass

# 不好
def test_register():
    pass
```

### 2. 每个测试只测试一件事

```python
# 好
def test_register_success():
    # 只测试成功注册
    pass

def test_register_duplicate_email():
    # 只测试重复邮箱
    pass

# 不好
def test_register():
    # 测试多种场景
    pass
```

### 3. 使用 AAA 模式

```python
def test_something():
    # Arrange - 准备
    user = User(email='test@example.com')
    
    # Act - 执行
    user.set_password('password123')
    
    # Assert - 验证
    assert user.has_password()
```

### 4. 使用 fixtures 避免重复代码

```python
# 不好
def test_1():
    user = User(email='test@example.com')
    user.set_password('password123')
    # 测试代码

def test_2():
    user = User(email='test@example.com')
    user.set_password('password123')
    # 测试代码

# 好
@pytest.fixture
def test_user():
    user = User(email='test@example.com')
    user.set_password('password123')
    return user

def test_1(test_user):
    # 测试代码

def test_2(test_user):
    # 测试代码
```

## 持续集成

### GitHub Actions 示例

创建 `.github/workflows/test.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        pytest --cov=app --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2
```

## 常见问题

### Q: 测试失败，提示数据库错误

A: 确保测试使用的是内存数据库（在 `config.py` 的 `TestingConfig` 中配置）。

### Q: 如何测试需要 OAuth 的功能？

A: 使用 Mock 或创建测试 fixtures。参考 `conftest.py` 中的 `oauth_user` fixture。

### Q: 如何跳过某些测试？

A: 使用 `@pytest.mark.skip` 装饰器：

```python
@pytest.mark.skip(reason="暂时跳过")
def test_something():
    pass
```

### Q: 如何只运行特定标记的测试？

A: 使用 `-m` 选项：

```bash
pytest -m slow  # 只运行标记为 slow 的测试
```

## 总结

- ✅ 使用 Pytest 作为测试框架
- ✅ 测试覆盖核心功能
- ✅ 使用 fixtures 简化测试
- ✅ 遵循测试最佳实践
- ✅ 生成覆盖率报告

目标：保持测试覆盖率 > 80%
