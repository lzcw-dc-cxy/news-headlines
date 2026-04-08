from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.db_config import get_database
from crud import users
from models.users import User
from schemas.users import UserRequest, UserAuthResponse, UserInfoResponse, UserUpdateRequest, UserChangePasswordRequest
from utils.auth import get_current_user
from utils.response import success_response

router = APIRouter(prefix="/api/user", tags=["users"]) # prefix是路由前缀；tags分组标签


@router.post("/register")
async def register(user_data: UserRequest,db: AsyncSession = Depends(get_database)):# 用户信息和db
    # 注册逻辑：验证用户信息 -> 创建用户 -> 生成Token -> 响应结果
    existing_user = await users.get_user_by_username(user_data.username, db)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户已存在")
    else:
        new_user = await users.create_user(user_data, db)
    token = await users.create_token(db, new_user.id)
    # return {
    #     "code": 200,
    #     "message": "注册成功",
    #     "data": {
    #         "token": token,
    #         "userInfo": {
    #             "id" : new_user.id,
    #             "username": new_user.username,
    #             "avatar": new_user.avatar,
    #             "bio": new_user.bio
    #         }
    #     }
    # }
    response_data = UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(new_user))
    return success_response(data=response_data)

@router.post("/login")
async def login(user_data: UserRequest,db: AsyncSession = Depends(get_database)):
    # 登录逻辑：验证用户信息 -> 生成Token -> 响应结果
    user = await users.authenticate_user(user_data.username, user_data.password, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    token = await users.create_token(db, user.id)
    response_data = UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(user))
    return success_response(message="登录成功", data=response_data )

# 获取用户信息：验证token -> 查询用户信息 -> 响应结果
@router.get("/info")
async def get_user_info(user: User = Depends(get_current_user)):

    return success_response(message="获取用户信息成功", data=UserInfoResponse.model_validate(user))


# 修改用户信息：验证token -> 更新（用户输入数据 put提交 -> 请求体参数 -> 定义Pydantic模型类） -> 响应结果
@router.put("/update")
async def update_user_info(user_data: UserUpdateRequest, user:User = Depends(get_current_user),
                           db: AsyncSession = Depends(get_database)):
    user = await users.update_user(db, user.username, user_data)
    return success_response(message="修改用户信息成功", data=UserInfoResponse.model_validate(user))

@router.put("/password")
async def update_user_password(
        password_data:UserChangePasswordRequest,
        user:User = Depends(get_current_user),
        db: AsyncSession = Depends(get_database)
):
    res = await users.change_password(db, user, password_data.old_password,password_data.new_password)
    if not res:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="修改密码失败")

    return success_response(message="修改用户密码成功", data=UserInfoResponse.model_validate(user))






