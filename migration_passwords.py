from db import get_connection
from security import hacher_mot_de_passe

connexion = get_connection()

try:
    with connexion.cursor() as curseur:
        curseur.execute(
            "SELECT id, mot_de_passe FROM utilisateurs FOR UPDATE"
        )

        utilisateurs = curseur.fetchall()

        migres = 0
        ignores = 0

        for utilisateur in utilisateurs:
            mot_de_passe = utilisateur["mot_de_passe"]

            if mot_de_passe.startswith("$argon2id$"):
                ignores += 1
                continue

            hash_stocke = hacher_mot_de_passe(mot_de_passe)

            curseur.execute(
                """
                UPDATE utilisateurs
                SET mot_de_passe = %s
                WHERE id = %s
                """,
                (hash_stocke, utilisateur["id"])
            )

            migres += 1

    connexion.commit()

    print("Migration terminee avec succes.")
    print("Utilisateurs migres :", migres)
    print("Utilisateurs deja migres :", ignores)

except Exception:
    connexion.rollback()
    print("Erreur : migration annulee.")
    raise SystemExit(1)

finally:
    connexion.close()
