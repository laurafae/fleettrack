import sqlite3
from typing import Optional, List, Dict, Any
from werkzeug.security import generate_password_hash, check_password_hash
from database.db_manager import get_connection

class UserRepository:

    @staticmethod
    def create_user(username: str, email: str, password: str, role_name: str = "user") -> int:
        """Crea un nuovo utente nel database e restituisce il suo ID."""
        hashed_pw = generate_password_hash(password)
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """SELECT id FROM roles WHERE name = ?""", (role_name,))
            role = cursor.fetchone() #fetchone() prende la prima riga trovata. Se role è vuoto, lanciamo un ValueError così il programma non va avanti
            if not role:
                raise ValueError (f"Ruolo {role_name} non trovato")

# """Inserire l'utente nella tabella users:
# Siccome nella tabella users abbiamo messo email TEXT UNIQUE, se qualcuno prova 
# a registrarsi con un'email già usata, SQLite lancia un errore chiamato 
# sqlite3.IntegrityError. Noi lo catturiamo con try ... except e lo trasformiamo in un 
# messaggio leggibile:"""

            try:
                cursor.execute("""
                INSERT INTO users (username, email, password_hash, role_id) VALUES (?, ?, ?, ?)
                """, (username, email, hashed_pw, role["id"])
                )
                conn.commit()  
                return cursor.lastrowid #cursor.lastrowid restituisce l'ID numerico automatico che il database ha appena assegnato all'ultima riga inserita.
            except sqlite3.IntegrityError:
                raise ValueError("E-Mail già registrata")
    @staticmethod         
    def authenticate(email: str, password: str) -> Optional[Dict[str, Any]]:
        """Permette autenticazione con email e password"""
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            SELECT u.id, username, u.email, u.password_hash, r.name AS role
            FROM users as u
            join roles as r ON u.role_id = r.id
            WHERE u.email = ?
            """, (email,))
            user = cursor.fetchone()
            if user and check_password_hash(user["password_hash"], password):
                return dict(user)
            else:
                return None
            
#Fai la stessa SELECT di authenticate (senza password_hash e senza WHERE), 
#poi restituisci tutti i record trasformati in dizionari:
#return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_all_users() -> List[Dict[str, Any]]:
        """Restituisce una lista di tutti gli utenti e i loro ruoli"""
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            SELECT u.id, username, u.email, r.name AS role
            FROM users as u
            join roles as r ON u.role_id = r.id
            """)
            return [dict(row) for row in cursor.fetchall()]
        
    @staticmethod
    def search_users(query: str) -> List[dict[str, Any]]:
        """Ricerca utenti tramite username e/o email e/o ruolo"""
        with get_connection() as conn:
            cursor = conn.cursor()
            like_q = f"%{query.strip().lower()}%"
            cursor.execute("""
            SELECT u.id, username, u.email, r.name AS role
            FROM users as u
            join roles as r ON u.role_id = r.id
            WHERE LOWER(u.username) LIKE ? or u.email LIKE ?
            """, (like_q, like_q,))
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def update_user_role(user_id: int, new_role: str) -> bool:
        """Aggiorna dati utenti"""
        with get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                    SELECT id
                    FROM roles
                    WHERE name = ?
                    """,(new_role,))
                    role= cursor.fetchone()
                    if not role:
                         raise ValueError("Ruolo non valido")
                    cursor.execute("""
                    UPDATE users SET role_id = ? WHERE id = ?
                    """,(role["id"], user_id)
                    )
                    conn.commit()
                    return cursor.rowcount > 0
    @staticmethod
    def delete_user(user_id: int) -> bool:
        """Elimina utenti"""
        with get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                    DELETE FROM users WHERE id = ?  
                    """,(user_id,))
                    conn.commit()
                    return cursor.rowcount > 0

    @staticmethod
    def get_all_roles() -> List[Dict[str, Any]]:
        """Restituisce una lista di tutti i ruoli"""
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            SELECT *
            FROM roles
            """)
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def create_role(role_name: str) -> int:
        """Crea un nuovo ruolo nel database e restituisce il suo ID."""
        with get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("""
                INSERT INTO roles (name) VALUES (?)
                """, (role_name,)
                )
                conn.commit()  
                return cursor.lastrowid #cursor.lastrowid restituisce l'ID numerico automatico che il database ha appena assegnato all'ultima riga inserita.
            except sqlite3.IntegrityError:
                raise ValueError("Ruolo già esistente")

    @staticmethod
    def delete_role(role_id: int) -> bool:
        """Elimina ruoli"""
        with get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("""
                DELETE FROM roles WHERE id = ?  
                """,(role_id,))
                conn.commit()
                return cursor.rowcount > 0
            except sqlite3.IntegrityError:
                 raise ValueError("Ruolo in uso: impossibile eliminare")

#TRY... EXCEPT in delete role ma non in delete user perchè nella tabella users 
#abbiamo messo ON DELETE RESTRICT, quindi se l'admin prova a cancellare il ruolo user 
# mentre esistono utenti registrati, SQLite solleva IntegrityError e quel 
# try...except lo trasforma in un messaggio esplicativo.