from decimal import Decimal
from db import lire, ecrire, get_connection
from security import (
    hacher_mot_de_passe,
    verifier_mot_de_passe
)


class ErreurVirement(Exception):
    def __init__(self, message, status_code=409):
        super().__init__(message)
        self.status_code = status_code


def trouver_utilisateur(login, mot_de_passe):
    sql = """
        SELECT id, login, mot_de_passe, role
        FROM utilisateurs
        WHERE login = %s
    """

    lignes = lire(sql, (login,), role="lecteur")

    if not lignes:
        return None

    utilisateur = lignes[0]

    if not verifier_mot_de_passe(
        mot_de_passe,
        utilisateur["mot_de_passe"]
    ):
        return None

    return {
        "id": utilisateur["id"],
        "login": utilisateur["login"],
        "role": utilisateur["role"]
    }


def creer_utilisateur(login, mot_de_passe, role, *, role_sql):
    hash_stocke = hacher_mot_de_passe(mot_de_passe)

    sql = """
        INSERT INTO utilisateurs (login, mot_de_passe, role)
        VALUES (%s, %s, %s)
    """

    return ecrire(sql, (login, hash_stocke, role), role=role_sql)


def lister_utilisateurs(*, role):
    return lire(
        "SELECT id, login, role FROM utilisateurs"
    , role=role)


def lister_clients(nom=None, *, role):
    if nom:
        sql = """
            SELECT id, nom, prenom, email, telephone
            FROM clients
            WHERE nom LIKE %s
        """

        return lire(sql, (f"%{nom}%",), role=role)

    return lire(
        "SELECT id, nom, prenom, email, telephone FROM clients"
    , role=role)


def trouver_client(id_client, *, role):
    sql = """
        SELECT id, nom, prenom, email, telephone
        FROM clients
        WHERE id = %s
    """

    lignes = lire(sql, (id_client,), role=role)

    return lignes[0] if lignes else None


def creer_client(nom, prenom, email, telephone, *, role):
    sql = """
        INSERT INTO clients (nom, prenom, email, telephone)
        VALUES (%s, %s, %s, %s)
    """

    return ecrire(
        sql, (nom, prenom, email, telephone)
    , role=role)


def modifier_client(
    id_client, nom, prenom, email, telephone
, *, role):
    sql = """
        UPDATE clients
        SET nom = %s, prenom = %s,
            email = %s, telephone = %s
        WHERE id = %s
    """

    ecrire(
        sql,
        (nom, prenom, email, telephone, id_client)
    , role=role)


def supprimer_client(id_client, *, role):
    ecrire(
        "DELETE FROM clients WHERE id = %s",
        (id_client,)
    , role=role)


def lister_comptes(*, role):
    return lire(
        "SELECT id, client_id, iban, solde FROM comptes"
    , role=role)


def trouver_compte(id_compte, *, role):
    sql = """
        SELECT id, client_id, iban, solde
        FROM comptes
        WHERE id = %s
    """

    lignes = lire(sql, (id_compte,), role=role)

    return lignes[0] if lignes else None


def lister_transactions(compte_id=None, *, role):
    if compte_id is not None:
        sql = """
            SELECT * FROM transactions
            WHERE compte_id = %s
            ORDER BY date_operation DESC
        """

        return lire(sql, (compte_id,), role=role)

    return lire(
        "SELECT * FROM transactions ORDER BY date_operation DESC"
    , role=role)


def virement(source, destination, montant, *, role):

    montant = Decimal(str(montant))

    if (
        not montant.is_finite()
        or montant <= 0
        or montant > Decimal("10000")
        or montant != montant.quantize(Decimal("0.01"))
    ):
        raise ErreurVirement("Montant invalide", 422)

    if source == destination:
        raise ErreurVirement(
            "Les comptes doivent etre distincts", 422
        )

    connexion = get_connection(role)

    try:
        connexion.begin()

        with connexion.cursor() as curseur:

            curseur.execute("""
                SELECT id, solde
                FROM comptes
                WHERE id IN (%s, %s)
                ORDER BY id
                FOR UPDATE
            """, (source, destination))

            comptes = {
                compte["id"]: compte["solde"]
                for compte in curseur.fetchall()
            }

            if source not in comptes:
                raise ErreurVirement(
                    "Compte source introuvable", 404
                )

            if destination not in comptes:
                raise ErreurVirement(
                    "Compte destination introuvable", 404
                )

            if comptes[source] < montant:
                raise ErreurVirement(
                    "Solde insuffisant", 409
                )

            if comptes[destination] + montant > Decimal(
                "9999999999.99"
            ):
                raise ErreurVirement(
                    "Plafond du solde depasse", 409
                )

            curseur.execute("""
                UPDATE comptes
                SET solde = solde - %s
                WHERE id = %s
            """, (montant, source))

            curseur.execute("""
                UPDATE comptes
                SET solde = solde + %s
                WHERE id = %s
            """, (montant, destination))

            curseur.execute("""
                INSERT INTO transactions
                (compte_id, montant, libelle)
                VALUES (%s, %s, %s)
            """, (source, -montant, "Virement emis"))

            curseur.execute("""
                INSERT INTO transactions
                (compte_id, montant, libelle)
                VALUES (%s, %s, %s)
            """, (destination, montant, "Virement recu"))

        connexion.commit()

    except Exception:
        connexion.rollback()
        raise

    finally:
        connexion.close()
