"""
扩展初始化
==========

初始化 Flask 扩展，保持最小化依赖。

核心扩展：
- SQLAlchemy: 数据库 ORM
- Migrate: 数据库迁移
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# 数据库
db = SQLAlchemy()

# 数据库迁移
migrate = Migrate()
