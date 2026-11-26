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

def user_dashboard(user: Dict[str, Any]) -> None:
    """Inizializza la dashboard dell'utente"""  

    #Ricevere user (un dizionario con i dati dell'utente loggato)
    # e avviare un ciclo infinito per mostrare le opzioni a schermo
    # (aggiungi, visualizza, cerca, modifica, elimina veicolo, logout — 
    # più l'opzione admin solo se user["role"] == "admin").

    while True:
        print(f"Benvenuto, {user['username']}! Scegli un'opzione: ")
        try:
            if user["role"] == "admin":
                print("Digita 6 per Pannello Admin.")
            options = input("Digita 1 per Aggiungere un veicolo. \nDigita 2 per visualizzare i tuoi veicoli. \nDigita 3 per cercare tra i tuoi veicoli. \nDigita 4 per modificare un veicolo. \nDigita 5 per eliminare un veicolo. \nDigita 0 per uscire.").strip()

            if options == "0":
                print("Uscita dal menu. Arrivederci!")
                break
            elif options == "1":
                VehicleRepository.add_vehicle()
            elif options == "2":
                VehicleRepository.get_vehicles_by_user()
            elif options == "3":
                VehicleRepository.search_vehicles()
            elif options == "4":
                VehicleRepository.update_vehicle()
            elif options == "5":
                VehicleRepository.delete_vehicle()
            elif options == "6" and user["role"] == "admin":
                admin_dashboard(user)
            else:
                print("Selezione non valida")
        except ValueError as e:
            print(f"Errore: {e}")
        except Exception as e:
            print(f"Errore: {e}")

