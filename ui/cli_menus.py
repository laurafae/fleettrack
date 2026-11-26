from typing import Dict, Any
from models.user_repository import UserRepository
from models.vehicle_repository import VehicleRepository
from utils.validators import (
    validate_email,
    validate_non_empty_string,
    validate_password,
    validate_license_plate,
    validate_year,
    validate_mileage
)

def handle_registration()->None:
    """Processo di registrazione nuovo utente"""
    print("====REGISTRAZIONE====")
    try:
        nome_utente_input =  validate_non_empty_string(input("Inserisci Nome utente: "), "Username")
        email_input = validate_email(input("Inserisci indirizzo email: "))
        password_input = validate_password(input("Inserisci la password: "))
        uid = UserRepository.create_user(nome_utente_input, email_input, password_input)
        print(f"{uid} registrato correttamente!")
    except ValueError as e:
        print(f"Errore: {e}")
    except Exception as e:
        print(f"Errore: {e}")
        
def handle_login() -> Dict[str, Any] | None:
    """Processo di login utenti"""
    print("====LOGIN====")
    try:
        email_input = validate_email(input("Inserisci indirizzo email: "))
        password_input = validate_password(input("Inserisci la password: "))
        user =  UserRepository.authenticate(email_input, password_input)
        if user:
            print(f"Benvenuto, {user['username']}! Il tuo ruolo è: {user['role'].upper()}")
            return user
        else:
            print("Credenziali errate.")
            return None
        
    except ValueError as e:
        print(f"Errore: {e}")
        return None