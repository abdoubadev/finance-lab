from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field, EmailStr, ConfigDict


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid")

    login: str = Field(
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_.-]+$"
    )

    mot_de_passe: str = Field(
        min_length=8,
        max_length=100
    )


class Inscription(Login):
    role: Literal[
        "lecteur",
        "gestionnaire",
        "admin"
    ] = "lecteur"


class Client(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    nom: str = Field(min_length=1, max_length=80)

    prenom: str = Field(min_length=1, max_length=80)

    email: EmailStr = Field(max_length=120)

    telephone: str = Field(
        default="",
        max_length=20,
        pattern=r"^[0-9 +]*$"
    )


class Virement(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: int = Field(gt=0)

    destination: int = Field(gt=0)

    montant: Decimal = Field(
        gt=0,
        le=10000,
        decimal_places=2
    )
