import logging
from html import escape

from fastapi import Depends, FastAPI, Request, Path, Query
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pymysql.err import IntegrityError

import depot

from models import Login, Inscription, Client, Virement
from security import (
    creer_token,
    utilisateur_connecte,
    roles_autorises,
    masquer_iban
)

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="Finance Lab API", debug=False)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:8000",
        "http://localhost:8000"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"]
)

gestionnaire_ou_admin = roles_autorises(
    "gestionnaire", "admin"
)

admin_uniquement = roles_autorises("admin")


@app.exception_handler(RequestValidationError)
async def erreur_validation(request, exc):
    return JSONResponse(
        status_code=422,
        content={"message": "Donnees invalides"}
    )


@app.exception_handler(IntegrityError)
async def erreur_integrite(request, exc):
    logger.warning("Conflit d'integrite sur %s", request.url.path)

    return JSONResponse(
        status_code=409,
        content={"message": "Conflit d'integrite des donnees"}
    )


@app.exception_handler(Exception)
async def erreur_globale(request: Request, exc: Exception):
    logger.error(
        "Erreur interne sur %s",
        request.url.path,
        exc_info=exc
    )

    return JSONResponse(
        status_code=500,
        content={"message": "Erreur interne du serveur"}
    )


@app.post("/login")
def login(donnees: Login):
    utilisateur = depot.trouver_utilisateur(
        donnees.login,
        donnees.mot_de_passe
    )

    if not utilisateur:
        return JSONResponse(
            status_code=401,
            content={"message": "Identifiants incorrects"}
        )

    return {
        "access_token": creer_token(utilisateur),
        "token_type": "bearer",
        "expires_in": 900,
        "utilisateur": utilisateur
    }


@app.post("/inscription", status_code=201)
def inscription(
    donnees: Inscription,
    utilisateur=Depends(admin_uniquement)
):
    id_user = depot.creer_utilisateur(
        donnees.login,
        donnees.mot_de_passe,
        donnees.role
    , role_sql=utilisateur["role"])

    return {"id": id_user}


@app.get("/utilisateurs")
def utilisateurs(utilisateur=Depends(admin_uniquement)):
    return depot.lister_utilisateurs(role=utilisateur["role"])


@app.get("/clients")
def clients(
    nom: str | None = Query(default=None, max_length=80),
    utilisateur=Depends(utilisateur_connecte)
):
    return depot.lister_clients(nom, role=utilisateur["role"])


@app.get("/clients/{id_client}")
def un_client(
    id_client: int = Path(gt=0),
    utilisateur=Depends(utilisateur_connecte)
):
    client = depot.trouver_client(id_client, role=utilisateur["role"])

    if not client:
        return JSONResponse(
            status_code=404,
            content={"message": "Client introuvable"}
        )

    return client


@app.get(
    "/clients/{id_client}/fiche",
    response_class=HTMLResponse
)
def fiche_client(
    id_client: int = Path(gt=0),
    utilisateur=Depends(utilisateur_connecte)
):
    client = depot.trouver_client(id_client, role=utilisateur["role"])

    if not client:
        return HTMLResponse(
            "<h1>Client introuvable</h1>",
            status_code=404
        )

    nom = escape(str(client["nom"]))
    prenom = escape(str(client["prenom"]))
    email = escape(str(client["email"]))
    telephone = escape(str(client["telephone"] or ""))

    return f"""
    <html>
      <body>
        <h1>Fiche client</h1>
        <p>Nom : {nom}</p>
        <p>Prenom : {prenom}</p>
        <p>Email : {email}</p>
        <p>Telephone : {telephone}</p>
      </body>
    </html>
    """


@app.post("/clients", status_code=201)
def creer_client(
    donnees: Client,
    utilisateur=Depends(gestionnaire_ou_admin)
):
    id_client = depot.creer_client(
        donnees.nom,
        donnees.prenom,
        donnees.email,
        donnees.telephone
    , role=utilisateur["role"])

    return {"id": id_client}


@app.put("/clients/{id_client}")
def modifier_client(
    donnees: Client,
    id_client: int = Path(gt=0),
    utilisateur=Depends(gestionnaire_ou_admin)
):
    if not depot.trouver_client(id_client, role=utilisateur["role"]):
        return JSONResponse(
            status_code=404,
            content={"message": "Client introuvable"}
        )

    depot.modifier_client(
        id_client,
        donnees.nom,
        donnees.prenom,
        donnees.email,
        donnees.telephone
    , role=utilisateur["role"])

    return {"message": "Client modifie"}


@app.delete("/clients/{id_client}", status_code=204)
def supprimer_client(
    id_client: int = Path(gt=0),
    utilisateur=Depends(admin_uniquement)
):
    if not depot.trouver_client(id_client, role=utilisateur["role"]):
        return JSONResponse(
            status_code=404,
            content={"message": "Client introuvable"}
        )

    depot.supprimer_client(id_client, role=utilisateur["role"])


@app.get("/comptes")
def comptes(utilisateur=Depends(utilisateur_connecte)):
    resultats = depot.lister_comptes(role=utilisateur["role"])

    if utilisateur["role"] == "lecteur":
        for compte in resultats:
            compte["iban"] = masquer_iban(compte["iban"])

    return resultats


@app.get("/comptes/{id_compte}")
def un_compte(
    id_compte: int = Path(gt=0),
    utilisateur=Depends(utilisateur_connecte)
):
    compte = depot.trouver_compte(id_compte, role=utilisateur["role"])

    if not compte:
        return JSONResponse(
            status_code=404,
            content={"message": "Compte introuvable"}
        )

    if utilisateur["role"] == "lecteur":
        compte["iban"] = masquer_iban(compte["iban"])

    return compte


@app.get("/transactions")
def transactions(
    compte_id: int | None = Query(default=None, gt=0),
    utilisateur=Depends(utilisateur_connecte)
):
    return depot.lister_transactions(compte_id, role=utilisateur["role"])


@app.post("/virements", status_code=201)
def faire_virement(
    donnees: Virement,
    utilisateur=Depends(gestionnaire_ou_admin)
):
    try:
        depot.virement(
            donnees.source,
            donnees.destination,
            donnees.montant
        , role=utilisateur["role"])

    except depot.ErreurVirement as exc:
        return JSONResponse(
            status_code=exc.status_code,
            content={"message": str(exc)}
        )

    return {"message": "Virement effectue"}
