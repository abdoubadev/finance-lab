
from db import lire, ecrire
from security import hacher_mot_de_passe, verifier_mot_de_passe


# ---------- Utilisateurs ----------

def trouver_utilisateur(login, mot_de_passe):
    sql = """
        SELECT id, login, mot_de_passe, role
        FROM utilisateurs
        WHERE login = %s
    """

    lignes = lire(sql, (login,))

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


def creer_utilisateur(login, mot_de_passe, role):
    hash_stocke = hacher_mot_de_passe(mot_de_passe)

    sql = """
        INSERT INTO utilisateurs (login, mot_de_passe, role)
        VALUES (%s, %s, %s)
    """

    return ecrire(sql, (login, hash_stocke, role))


def lister_utilisateurs():
    return lire(
        "SELECT id, login, role FROM utilisateurs"
    )


# ---------- Clients ----------

def lister_clients(nom=None):
    if nom:
        sql = """
            SELECT id, nom, prenom, email, telephone
            FROM clients
            WHERE nom LIKE %s
        """
        return lire(sql, (f"%{nom}%",))

    return lire(
        "SELECT id, nom, prenom, email, telephone FROM clients"
    )


def trouver_client(id_client):
    sql = """
        SELECT id, nom, prenom, email, telephone
        FROM clients
        WHERE id = %s
    """

    lignes = lire(sql, (id_client,))

    return lignes[0] if lignes else None


def creer_client(nom, prenom, email, telephone):
    sql = """
        INSERT INTO clients (nom, prenom, email, telephone)
        VALUES (%s, %s, %s, %s)
    """

    return ecrire(sql, (nom, prenom, email, telephone))


def modifier_client(id_client, nom, prenom, email, telephone):
    sql = """
        UPDATE clients
        SET nom = %s, prenom = %s, email = %s, telephone = %s
        WHERE id = %s
    """

    ecrire(sql, (nom, prenom, email, telephone, id_client))


def supprimer_client(id_client):
    ecrire(
        "DELETE FROM clients WHERE id = %s",
        (id_client,)
    )


# ---------- Comptes et transactions ----------

def lister_comptes():
    return lire(
        "SELECT id, client_id, iban, solde FROM comptes"
    )


def trouver_compte(id_compte):
    sql = """
        SELECT id, client_id, iban, solde
        FROM comptes
        WHERE id = %s
    """

    lignes = lire(sql, (id_compte,))

    return lignes[0] if lignes else None


def lister_transactions(compte_id=None):
    if compte_id is not None:
        sql = """
            SELECT * FROM transactions
            WHERE compte_id = %s
            ORDER BY date_operation DESC
        """

        return lire(sql, (compte_id,))

    return lire(
        "SELECT * FROM transactions ORDER BY date_operation DESC"
    )


def virement(source, destination, montant):
    ecrire(
        "UPDATE comptes SET solde = solde - %s WHERE id = %s",
        (montant, source)
    )

    ecrire(
        "UPDATE comptes SET solde = solde + %s WHERE id = %s",
        (montant, destination)
    )

    ecrire(
        """
        INSERT INTO transactions (compte_id, montant, libelle)
        VALUES (%s, -(%s), %s)
        """,
        (source, montant, "Virement émis")
    )

    ecrire(
        """
        INSERT INTO transactions (compte_id, montant, libelle)
        VALUES (%s, %s, %s)
        """,
        (destination, montant, "Virement reçu")
    )

