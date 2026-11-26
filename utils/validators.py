import re


def validate_email(email: str) -> str:
    """Normalizza l'email in minuscolo e ne verifica la sintassi."""
    clean_email = email.strip().lower()
    if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", clean_email):
        raise ValueError("Formato email non valido.")
    return clean_email


def validate_non_empty_string(value: str, field_name: str, min_len: int = 2) -> str:
    """Verifica che una stringa non sia vuota e rispetti la lunghezza minima."""
    clean_val = value.strip()
    if len(clean_val) < min_len:
        raise ValueError(f"Il campo '{field_name}' deve avere almeno {min_len} caratteri.")
    return clean_val


def validate_password(password: str) -> str:
    """Verifica i requisiti minimi della password."""
    clean_password = password.strip()
    if len(clean_password) < 6:
        raise ValueError("La password deve contenere almeno 6 caratteri.")
    return clean_password


def validate_license_plate(plate: str) -> str:
    """Normalizza in maiuscolo e verifica il formato targa italiana (es. AB123CD)."""
    clean_plate = plate.strip().upper().replace(" ", "")
    if not re.match(r"^[A-Z]{2}[0-9]{3}[A-Z]{2}$", clean_plate):
        raise ValueError("Targa non valida. Usa il formato standard italiano (es. AB123CD).")
    return clean_plate


def validate_year(year_str: str) -> int:
    """Valida l'anno di immatricolazione del veicolo."""
    try:
        year = int(year_str.strip())
    except ValueError:
        raise ValueError("L'anno deve essere un numero intero.")
    if year < 1950 or year > 2026:
        raise ValueError("Inserisci un anno compreso tra 1950 e 2026.")
    return year


def validate_mileage(km_str: str) -> int:
    """Valida i chilometri percorsi (numero intero positivo)."""
    try:
        km = int(km_str.strip())
    except ValueError:
        raise ValueError("Il chilometraggio deve essere un numero intero.")
    if km < 0 or km > 2_000_000:
        raise ValueError("Il chilometraggio deve essere compreso tra 0 e 2.000.000 km.")
    return km