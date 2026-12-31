from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from fast_zero.database import get_session
from fast_zero.models import User
from fast_zero.schemas import Token, TokenPair
from fast_zero.security import (
    create_access_token,
    create_refresh_token,
    get_user_from_refresh_token,
    verify_password,
)

router = APIRouter(prefix='/auth', tags=['Autenticação'])

Session = Annotated[AsyncSession, Depends(get_session)]
OAuth2Form = Annotated[OAuth2PasswordRequestForm, Depends()]


@router.post('/token', response_model=TokenPair, summary='Entrar')
async def login_for_access_token(
    form_data: OAuth2Form,
    session: Session,
):
    user = await session.scalar(
        select(User).where(User.email == form_data.username)
    )

    if not user:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Incorrect email or Password',
        )

    if not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Incorrect email or Password',
        )

    data = {'sub': str(user.id)}
    return {
        'access_token': create_access_token(data),
        'refresh_token': create_refresh_token(data),
        'token_type': 'Bearer',
    }


@router.post(
    '/refresh_token', response_model=Token, summary='Renovar o acesso'
)
async def refresh_access_token(
    user: Annotated[User, Depends(get_user_from_refresh_token)],
):
    new_access_token = create_access_token(data={'sub': str(user.id)})

    return {'access_token': new_access_token, 'token_type': 'Bearer'}
