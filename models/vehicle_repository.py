import sqlite3
from typing import Optional, List, Dict, Any
from werkzeug.security import generate_password_hash, check_password_hash
from database.db_manager import get_connection

class VehicleRepository:


    @staticmethod
    def add_vehicle(plate: str, brand_model: str, year: int, mileage: int, user_id: int) -> int:
        """Aggiunge un nuovo veicolo nel database e restituisce il suo ID."""
        with get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("""
                INSERT INTO vehicles (plate, brand_model, year, mileage, user_id) VALUES (?, ?, ?, ?, ?)
                """, (plate, brand_model, year, mileage, user_id)
                )
                conn.commit()  
                return cursor.lastrowid #cursor.lastrowid restituisce l'ID numerico automatico che il database ha appena assegnato all'ultima riga inserita.
            except sqlite3.IntegrityError:
                raise ValueError("Veicolo già registrato")
            
    @staticmethod         
    def get_vehicles_by_user(user_id: int) -> List[Dict[str, Any]]:
        """Mostra ad un utente la lista di tutti i suoi veicoli"""
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            SELECT * FROM vehicles
            WHERE user_id = ?""", (user_id,))
            return [dict(row) for row in cursor.fetchall()]

            
#Fai la stessa SELECT di authenticate (senza password_hash e senza WHERE), 
#poi restituisci tutti i record trasformati in dizionari:
#return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_all_vehicles_admin() -> List[Dict[str, Any]]:
        """Restituisce ad un amministratore una lista di tutti i veicoli registrati"""
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            SELECT v.id, v.plate, v.brand_model, v.year, v.mileage, u.username as owner FROM vehicles as v
            JOIN users as u ON u.id = v.user_id
            JOIN roles as r ON u.role_id = r.id
            """)
            return [dict(row) for row in cursor.fetchall()]
        
    @staticmethod
    def search_vehicles(keyword: str, user_id: int | None = None) -> List[dict[str, Any]]:
        """Ricerca veicoli registrati"""
        with get_connection() as conn:
            cursor = conn.cursor()
            like_key = f"%{keyword.strip().lower()}%"
            if user_id is not None:
                cursor.execute("""
                SELECT * FROM vehicles v
                WHERE user_id = ? AND (LOWER(v.plate) LIKE ? or LOWER(v.brand_model) LIKE ?)
                """, (user_id, like_key, like_key))
                return [dict(row) for row in cursor.fetchall()]
            else:
                cursor.execute("""
                SELECT v.id, v.plate, v.brand_model, v.year, v.mileage, u.username as owner FROM vehicles v
                JOIN users u ON u.id = v.user_id
                WHERE LOWER(v.plate) LIKE ? or LOWER(v.brand_model) LIKE ?
                """, (like_key, like_key))
                return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def update_vehicle(vehicle_id: int, brand_model: str, year: int, mileage: int, user_id: int | None = None) -> bool:
        """Aggiorna dati veicolo"""
        with get_connection() as conn:
                    cursor = conn.cursor()
                    if user_id is not None:
                        cursor.execute("""
                        UPDATE vehicles SET brand_model = ?, year = ?, mileage =? WHERE id = ? AND user_id = ?
                        """,(brand_model, year, mileage, vehicle_id, user_id)
                        )
                    else:
                        cursor.execute("""
                        UPDATE vehicles SET brand_model = ?, year = ?, mileage =? WHERE id = ?
                        """,(brand_model, year, mileage, vehicle_id)
                        )
                    conn.commit()
                    return cursor.rowcount > 0
                    
    @staticmethod
    def delete_vehicle(vehicle_id: int, user_id: int | None = None) -> bool:
        """Elimina veicolo"""
        with get_connection() as conn:
            cursor = conn.cursor()
            if user_id is not None:
                cursor.execute("""
                DELETE FROM vehicles WHERE id =? and user_id=? """, (vehicle_id, user_id))
            else:
                cursor.execute("""
                DELETE FROM vehicles WHERE id =?""", (vehicle_id,))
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