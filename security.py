from argon2 import PasswordHasher
from argon2.exceptions import (
    VerifyMismatchError,
    VerificationError,
    InvalidHashError
)

ph = PasswordHasher()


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
