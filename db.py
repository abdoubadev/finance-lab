import pymysql
import config


def get_connection(role):

    if role not in config.DB_ROLES:
        raise ValueError("Role non autorise")

    identifiants = config.DB_ROLES[role]

    return pymysql.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=identifiants["user"],
        password=identifiants["password"],
        database=config.DB_NAME,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False
    )


def lire(sql, params=None, *, role):

    connexion = get_connection(role)

    try:
        with connexion.cursor() as curseur:
            curseur.execute(sql, params)
            return curseur.fetchall()

    finally:
        connexion.close()


def ecrire(sql, params=None, *, role):

    connexion = get_connection(role)

    try:
        with connexion.cursor() as curseur:
            curseur.execute(sql, params)
            identifiant = curseur.lastrowid

        connexion.commit()
        return identifiant

    except Exception:
        connexion.rollback()
        raise

    finally:
        connexion.close()
