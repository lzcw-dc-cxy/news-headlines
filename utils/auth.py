from fastapi import Header, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.db_config import get_database
from crud.users import get_user_by_token


# 整合 根据token查询用户，返回用户
async def get_current_user(
        authorization: str = Header(...,alias="Authorization"),
        db: AsyncSession = Depends(get_database)
):
    # token = authorization.split(" ")[1]
    # token = authorization.replace("Bearer ", "")
    token =  authorization
    user = await get_user_by_token(token,db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=token)
    return user