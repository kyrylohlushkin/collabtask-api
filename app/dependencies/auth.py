from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from starlette import status

from app.core.config import settings

# Token extraction logic targeting the login endpoint
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


def get_current_username(token: str = Depends(oauth2_scheme)):
    """
    Decodes and validates the JWT to extract the user identity.
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        username = payload.get("sub")

        # Basic claim validation
        if username is None:
            raise HTTPException(status_code=401, detail='Invalid credentials')

        return username

    except JWTError:
        # Catch-all for signature expiration or malformed tokens
        raise HTTPException(status_code=401, detail='Invalid credentials')
