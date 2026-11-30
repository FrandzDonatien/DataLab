
from src.core.database import test_connection

def main():
    try:
        result = test_connection()

        print("=" * 50)
        print("RA INTELLIGENCE - DATABASE CONNECTION")
        print("=" * 50)

        print("Connexion PostgreSQL : SUCCESS")
        print(f"Base de données : {result[1]}")
        print(f"Version PostgreSQL : {result[0]}")

    except Exception as error:
        print("Connexion PostgreSQL : FAILED")
        print(f"Erreur : {error}")

if __name__ == "__main__":
    main()