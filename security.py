
import os
import jwt

from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from argon2 import PasswordHasher
from argon2.exceptions import (
    VerifyMismatchError,
    VerificationError,
    InvalidHashError
)

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

load_dotenv()

ph = PasswordHasher()

JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_MINUTES = 15

bearer = HTTPBearer(auto_error=False)


# ---------- Mots de passe ----------

def hacher_mot_de_passe(mot_de_passe: str) -> str:
    return ph.hash(mot_de_passe)


def verifier_mot_de_passe(
    mot_de_passe: str,
    hash_stocke: str
) -> bool:
    try:
        return ph.verify(hash_stocke, mot_de_passe)
    except (
        VerifyMismatchError,
        VerificationError,
        InvalidHashError
    ):
        return False


# ---------- JWT ----------

def creer_token(utilisateur):
    maintenant = datetime.now(timezone.utc)

    payload = {
        "sub": str(utilisateur["id"]),
        "login": utilisateur["login"],
        "role": utilisateur["role"],
        "iat": maintenant,
        "exp": maintenant + timedelta(
            minutes=JWT_EXPIRATION_MINUTES
        )
    }

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )


def utilisateur_connecte(
    credentials: HTTPAuthorizationCredentials = Depends(bearer)
):
    erreur = HTTPException(
        status_code=401,
        detail="Authentification requise ou jeton invalide",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise erreur

    try:
        payload = jwt.decode(
            credentials.credentials,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
            options={
                "require": ["sub", "login", "role", "iat", "exp"]
            }
        )

        if payload["role"] not in (
            "lecteur", "gestionnaire", "admin"
        ):
            raise erreur

        return payload

    except jwt.InvalidTokenError:
        raise erreur


# ---------- Contrôle des rôles ----------

def roles_autorises(*roles):
    def verifier_role(
        utilisateur=Depends(utilisateur_connecte)
    ):
        if utilisateur["role"] not in roles:
            raise HTTPException(
                status_code=403,
                detail="Droits insuffisants"
            )

        return utilisateur

    return verifier_role


# ---------- Protection des IBAN ----------

def masquer_iban(iban: str) -> str:
    return iban[:4] + "*" * max(0, len(iban) - 8) + iban[-4:]

