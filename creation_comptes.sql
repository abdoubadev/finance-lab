-- Finance Lab : création des comptes applicatifs
-- Les nouveaux comptes sont verrouillés jusqu'à
-- la configuration de leurs mots de passe locaux.

CREATE USER IF NOT EXISTS 'finance_lecteur'@'127.0.0.1' ACCOUNT LOCK;
CREATE USER IF NOT EXISTS 'finance_gestionnaire'@'127.0.0.1' ACCOUNT LOCK;
CREATE USER IF NOT EXISTS 'finance_admin'@'127.0.0.1' ACCOUNT LOCK;
-- Finance Lab - Least privilege configuration
-- Accounts must be created beforehand.
-- No passwords are stored in this script.

-- Reader
GRANT SELECT ON finance_lab.clients
TO 'finance_lecteur'@'127.0.0.1';

GRANT SELECT ON finance_lab.comptes
TO 'finance_lecteur'@'127.0.0.1';

GRANT SELECT ON finance_lab.transactions
TO 'finance_lecteur'@'127.0.0.1';

GRANT SELECT (id, login, role, mot_de_passe)
ON finance_lab.utilisateurs
TO 'finance_lecteur'@'127.0.0.1';

-- Manager
GRANT SELECT, INSERT, UPDATE
ON finance_lab.clients
TO 'finance_gestionnaire'@'127.0.0.1';

GRANT SELECT, UPDATE
ON finance_lab.comptes
TO 'finance_gestionnaire'@'127.0.0.1';

GRANT SELECT, INSERT
ON finance_lab.transactions
TO 'finance_gestionnaire'@'127.0.0.1';

-- Administrator
GRANT SELECT, INSERT, UPDATE, DELETE
ON finance_lab.*
TO 'finance_admin'@'127.0.0.1';
