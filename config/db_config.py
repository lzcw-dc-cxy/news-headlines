from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession, create_async_engine

# 数据库URL
ASYNC_DATABASE_URL = "mysql+aiomysql://root:123456@localhost/news_app"

# 创建异步引擎
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo = True,  # 可选，输出sql日志
    pool_size = 10, # 设置连接池活跃的连接数
    max_overflow = 20, # 允许额外的连接数
)

# 创建异步会话工厂
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine, # 绑定数据库引擎
    class_=AsyncSession, #指定会话类
    expire_on_commit=False # 提交后会话不过期，不会重新查询数据库
)

# 依赖项，用于获取数据库会话
async def get_database() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session # 返回数据库函数给路由处理函数
            await session.commit()  # 提交事务
        except Exception:
            await session.rollback() # 有异常，回滚
            raise
        finally:
            await session.close() # 关闭会话

















