from datetime import datetime, timedelta
from http import HTTPStatus
from zoneinfo import ZoneInfo

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jwt import InvalidTokenError, decode, encode
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from fast_zero.database import get_session
from fast_zero.models import User
from fast_zero.schemas import RefreshTokenRequest
from fast_zero.settings import Settings

settings = Settings()

ACCESS_TOKEN_TYPE = 'access'
REFRESH_TOKEN_TYPE = 'refresh'


oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/auth/token')

pwd_context = PasswordHash.recommended()


def get_password_hash(password: str):
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)


def _create_token(data: dict, token_type: str, expires_in: timedelta):
    to_encode = data | {
        'type': token_type,
        'exp': datetime.now(tz=ZoneInfo('UTC')) + expires_in,
    }

    return encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_access_token(data: dict):
    return _create_token(
        data,
        ACCESS_TOKEN_TYPE,
        timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )


def create_refresh_token(data: dict):
    return _create_token(
        data,
        REFRESH_TOKEN_TYPE,
        timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )


async def _get_user_from_token(
    session: AsyncSession, token: str, expected_type: str
):
    credentials_exception = HTTPException(
        status_code=HTTPStatus.UNAUTHORIZED,
        detail='Could not validate credentials',
        headers={'WWW-Authenticate': 'Bearer'},
    )
    try:
        payload = decode(
            token, settings.SECRET_KEY, algorithms=settings.ALGORITHM
        )
        user_id = int(payload.get('sub', ''))
    except InvalidTokenError, ValueError:
        raise credentials_exception

    if payload.get('type') != expected_type:
        raise credentials_exception

    user = await session.scalar(select(User).where(User.id == user_id))

    if not user:
        raise credentials_exception

    return user


async def get_current_user(
    session: AsyncSession = Depends(get_session),
    token: str = Depends(oauth2_scheme),
):
    return await _get_user_from_token(session, token, ACCESS_TOKEN_TYPE)


async def get_user_from_refresh_token(
    body: RefreshTokenRequest,
    session: AsyncSession = Depends(get_session),
):
    return await _get_user_from_token(
        session, body.refresh_token, REFRESH_TOKEN_TYPE
    )
