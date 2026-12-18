# Local Password Manager

<p align="center">
  <img src="ui/resources/icons/app_icon.svg" alt="Local Password Manager Logo" width="80" height="80" />
</p>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+"></a>
  <a href="https://riverbankcomputing.com/software/pyqt/"><img src="https://img.shields.io/badge/PyQt6-GUI-41CD52?style=flat-square&logo=qt&logoColor=white" alt="PyQt6"></a>
  <a href="https://github.com/pwh-p2p/argon2-cffi"><img src="https://img.shields.io/badge/Argon2id-KDF-E53935?style=flat-square" alt="Argon2id"></a>
  <a href="https://cryptography.io/"><img src="https://img.shields.io/badge/AES--256--GCM-AEAD-1E88E5?style=flat-square" alt="AES-256-GCM"></a>
  <a href="https://docs.pytest.org/"><img src="https://img.shields.io/badge/Pytest-Testing-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="Pytest"></a>
  <a href="https://pyinstaller.org/"><img src="https://img.shields.io/badge/PyInstaller-Executable%20Build-FF6F00?style=flat-square" alt="PyInstaller"></a>
  <a href="https://microsoft.com/windows"><img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Platform: Windows"></a>
  <img src="https://img.shields.io/badge/Release-Standalone%20.exe-2E7D32?style=flat-square" alt="Standalone .exe">
</p>

---

## Project Overview

4. **Decryption:** Entering the password decrypts and validates the vault. Incorrect passwords or corrupted files fail decryption immediately.
Local desktop password manager developed for **Software Testing and Quality Assurance** (*Testowanie i Jakość Oprogramowania*). All credentials are encrypted locally using **Argon2id** + **AES-256-GCM** with no external servers or cloud dependencies.

## Features

- **Vault Encryption:** Argon2id key derivation and AES-256-GCM authenticated encryption.
- **Category Management:** Organize, search, and filter entries by category.
- **Password Validator:** Real-time entropy calculation, dictionary, and sequence detection.
- **Password Generator:** Cryptographically secure random password generator.
- **Export & Import:** Encrypted JSON backup and plaintext JSON export.
- **Desktop UI:** PyQt6 interface with clipboard auto-clear.

---

## Running the Application

### Standalone `.exe` (Windows)
Download `PasswordManager.exe` from **[Releases](../../releases)** (or run `dist/PasswordManager.exe`).

### From Source (Python 3.10+)

```powershell
git clone https://github.com/KamilJop/Menad-er-Hase-.git
cd Menad-er-Hase-
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

### Build `.exe` (PyInstaller)

```powershell
pip install -r requirements-dev.txt
pyinstaller --clean --noconfirm PasswordManager.spec
```

---

## Testing

All 135 automated tests follow the **AAA (Arrange-Act-Assert)** convention.

```powershell
pytest                                                  # Run all tests
pytest --cov=core --cov=storage --cov-report=term-missing  # With coverage
pytest tests/unit/test_crypto.py -v                     # Single module
```

### Unit Tests (121)

- **[`tests/unit/test_crypto.py`](tests/unit/test_crypto.py)** *(33)*: Argon2id KDF determinism, salt/nonce uniqueness, AES-256-GCM roundtrips, tamper detection, invalid input handling.
- **[`tests/unit/test_validator.py`](tests/unit/test_validator.py)** *(32)*: Length rules, character diversity, Shannon entropy, dictionary & sequence penalties, strength classification.
- **[`tests/unit/test_models.py`](tests/unit/test_models.py)** *(27)*: `Entry`, `Category`, `Vault` models, serialization, CRUD operations, category filtering.
- **[`tests/unit/test_generator.py`](tests/unit/test_generator.py)** *(18)*: Secure password generation, charset constraints, length boundaries, config validation.
- **[`tests/unit/test_services_isolated.py`](tests/unit/test_services_isolated.py)** *(6)*: Isolated `VaultRepository` delegation and `ClipboardService` auto-clear timer.
- **[`tests/unit/test_path_resolver.py`](tests/unit/test_path_resolver.py)** *(5)*: Vault path resolution, directory creation, legacy vault migration.

### Integration Tests (14)

- **[`tests/integration/test_vault_workflow.py`](tests/integration/test_vault_workflow.py)** *(7)*: Full vault lifecycle on disk, wrong master password, bit-flip & header tamper detection, atomic writes.
- **[`tests/integration/test_export_import.py`](tests/integration/test_export_import.py)** *(4)*: Encrypted & plaintext JSON export/import roundtrips, wrong password rejection, browser export normalization.
- **[`tests/integration/test_ui_integration.py`](tests/integration/test_ui_integration.py)** *(3)*: PyQt6 UI integration (`pytest-qt`) for Welcome/Login, Entry/Import dialogs, and MainWindow filtering/search/delete.

---

## Manual Test Cases (TestCase)

Full formatted test case cards are maintained in **[`docs/MANUAL_TEST_CASES.md`](docs/MANUAL_TEST_CASES.md)** (23 manual test cases: `TC001`-`TC023`).

| ID | Tytuł | Warunki początkowe | Kroki testowe | Oczekiwany rezultat |
| :--- | :--- | :--- | :--- | :--- |
| `TC001` | Inicjalizacja nowego sejfu z poprawnym hasłem głównym | Brak pliku sejfu na dysku; widoczne okno `Password Manager - Welcome`. | 1. Wpisz `StrongMaster#2026!` w polu `"Enter password"`.<br>2. Wpisz `StrongMaster#2026!` w polu `"Confirm password"`.<br>3. Naciśnij przycisk `"Create Vault"`. | Zaszyfrowany plik sejfu zostaje utworzony na dysku, a aplikacja otwiera okno główne. |
| `TC002` | Walidacja niezgodności haseł przy tworzeniu sejfu | Brak pliku sejfu na dysku; widoczne okno `Password Manager - Welcome`. | 1. Wpisz `StrongMaster#2026!` w polu `"Enter password"`.<br>2. Wpisz `InneHaslo#2026!` w polu `"Confirm password"`.<br>3. Naciśnij przycisk `"Create Vault"`. | Sejf nie zostaje utworzony, a aplikacja wyświetla komunikat `"Passwords do not match."`. |
| `TC003` | Podgląd i ukrywanie hasła ikoną oka w oknie logowania | Na dysku istnieje sejf; widoczne okno `Password Manager - Unlock`. | 1. Wpisz `TestHaslo123` w polu `"Password"`.<br>2. Kliknij ikonę oka w polu `"Password"`.<br>3. Kliknij ikonę oka ponownie. | Po kroku 2 znaki hasła stają się widoczne, a po kroku 3 zostają ponownie zamaskowane kropkami. |
| `TC004` | Próba odblokowania sejfu błędnym hasłem głównym | Na dysku istnieje sejf; widoczne okno `Password Manager - Unlock`. | 1. Wpisz błędne hasło `ZleHaslo123!` w polu `"Password"`.<br>2. Naciśnij przycisk `"Unlock Passwords"`. | Sejf pozostaje zablokowany, a okno wyświetla komunikat o niepoprawnym haśle głównym. |
| `TC005` | Poprawne odblokowanie istniejącego sejfu | Na dysku istnieje sejf; widoczne okno `Password Manager - Unlock`. | 1. Wpisz poprawne hasło główne w polu `"Password"`.<br>2. Naciśnij przycisk `"Unlock Passwords"`. | Sejf zostaje odszyfrowany i otwiera się okno główne z zapisanymi wpisami. |
| `TC006` | Walidacja pustych pól obowiązkowych przy dodawaniu wpisu | Sejf jest odblokowany; otwarto okno dialogowe `"Add New Password"`. | 1. Pozostaw puste pola `Title`, `Username / Email` oraz `Password`.<br>2. Naciśnij przycisk `"Save"`. | Okno dialogowe nie zamyka się, wymagane pole zostaje oznaczone błędem, a wpis nie jest dodawany. |
| `TC007` | Wykrywanie słabego hasła słownikowego na pasku siły hasła | Otwarte okno dialogowe `"Add New Password"`. | 1. Wpisz `password` w polu hasła. | Pasek `StrengthBar` wskazuje najniższy poziom siły i wyświetla ostrzeżenie o popularnym haśle słownikowym. |
| `TC008` | Wykrywanie sekwencji klawiaturowej w długim haśle | Otwarte okno dialogowe `"Add New Password"`. | 1. Wpisz 18-znakowe hasło `Kx9!Qwerty@2Mz7#Lp` w polu hasła. | Walidator wykrywa fragment sekwencji klawiaturowej i wyświetla komunikat ostrzegawczy mimo dużej długości hasła. |
| `TC009` | Ocena silnego, losowego hasła na pasku siły hasła | Otwarte okno dialogowe `"Add New Password"`. | 1. Wpisz `Kx9!Mz2@Pt7#Qr4$` w polu hasła. | Pasek `StrengthBar` wypełnia się w pełni i wskazuje najwyższy poziom siły hasła bez ostrzeżeń o wzorcach. |
| `TC010` | Wygenerowanie hasła przyciskiem `"Generate"` i dodanie wpisu | Otwarte okno dialogowe `"Add New Password"`. | 1. Wpisz `Bank Millenium` w polu `Title` i `jan.kowalski` w `Username / Email`.<br>2. Wybierz kategorię `Finance`.<br>3. Naciśnij przycisk `"Generate"`.<br>4. Naciśnij przycisk `"Save"`. | Pole hasła wypełnia się losowym, silnym hasłem, okno zamyka się po zapisie, a karta `Bank Millenium` pojawia się w kategorii `Finance`. |
| `TC011` | Filtrowanie wpisów po kategorii w pasku bocznym | Sejf jest odblokowany i zawiera wpisy w różnych kategoriach (m.in. `Finance` i `Work`). | 1. Kliknij kategorię `Finance` w lewym pasku bocznym.<br>2. Kliknij kategorię `All`. | Po kroku 1 widoczne są wyłącznie wpisy z kategorii `Finance`, a po kroku 2 ponownie cała lista wpisów. |
| `TC012` | Wyszukiwanie wpisów po tytule | Sejf jest odblokowany i zawiera co najmniej 2 wpisy o różnych tytułach (np. `GitHub` i `Bank`). | 1. Wpisz `Git` w polu `"Search by title..."`.<br>2. Wyczyść pole wyszukiwania. | Po kroku 1 widoczny jest tylko pasujący wpis `GitHub`, a po kroku 2 wracają wszystkie wpisy. |
| `TC013` | Edycja istniejącego wpisu i zapis zmian na dysku | Sejf jest odblokowany i zawiera wybrany wpis testowy. | 1. Kliknij ikonę edycji na karcie wpisu.<br>2. Zmień hasło na `ZmienioneHaslo#2026!` i naciśnij `"Save"`.<br>3. Zablokuj sejf i odblokuj go ponownie. | Po ponownym otwarciu sejfu wpis zawiera zaktualizowane hasło `ZmienioneHaslo#2026!`. |
| `TC014` | Kopiowanie hasła do schowka i automatyczne czyszczenie po 30 sekundach | Sejf jest odblokowany; widoczna karta wpisu z przyciskiem kopiowania hasła. | 1. Naciśnij przycisk kopiowania hasła na karcie wpisu.<br>2. Wklej schowek (`Ctrl+V`) do notatnika.<br>3. Odczekaj 30 sekund i ponownie wklej (`Ctrl+V`). | W kroku 2 wkleja się skopiowane hasło, a po 30 sekundach schowek systemowy jest pusty. |
| `TC015` | Anulowanie usuwania wpisu przyciskiem `"No"` | Sejf jest odblokowany i zawiera wpis testowy. | 1. Naciśnij ikonę usuwania na karcie wpisu.<br>2. W oknie potwierdzenia `"Delete Password"` naciśnij `"No"`. | Okno dialogowe zamyka się, a wpis pozostaje na liście bez zmian. |
| `TC016` | Trwałe usunięcie wpisu przyciskiem `"Yes"` | Sejf jest odblokowany i zawiera wpis testowy. | 1. Naciśnij ikonę usuwania na karcie wpisu.<br>2. W oknie potwierdzenia `"Delete Password"` naciśnij `"Yes"`. | Wpis znika z listy, licznik kategorii aktualizuje się, a usunięcie jest trwale zapisane w pliku sejfu. |
| `TC017` | Eksport do zaszyfrowanej kopii zapasowej JSON | Sejf jest odblokowany i zawiera co najmniej 1 wpis. | 1. Kliknij `"Export"` i wybierz `"Encrypted Backup (.json) - Recommended"`.<br>2. Wskaż ścieżkę `backup.enc.json` przyciskiem `"Browse..."`.<br>3. Wpisz hasło eksportu w obu polach i naciśnij `"Export"`. | Powstaje plik `backup.enc.json` zawierający wyłącznie metadane (`Argon2id`, `AES-256-GCM`) i zaszyfrowane bajty bez jawnych haseł. |
| `TC018` | Anulowanie eksportu nieszyfrowanego JSON po ostrzeżeniu | Sejf jest odblokowany i zawiera co najmniej 1 wpis. | 1. Kliknij `"Export"` i wybierz `"Plaintext JSON (.json) - Unencrypted"`.<br>2. Wskaż ścieżkę docelową i naciśnij `"Export"`.<br>3. W oknie ostrzeżenia bezpieczeństwa kliknij `"No"`. | Eksport zostaje przerwany i żaden plik z jawnymi hasłami nie powstaje na dysku. |
| `TC019` | Eksport do nieszyfrowanego pliku JSON po potwierdzeniu | Sejf jest odblokowany i zawiera co najmniej 1 wpis. | 1. Kliknij `"Export"` i wybierz `"Plaintext JSON (.json) - Unencrypted"`.<br>2. Wskaż ścieżkę `export_plain.json` i naciśnij `"Export"`.<br>3. W oknie ostrzeżenia bezpieczeństwa kliknij `"Yes"`. | Na dysku powstaje czytelny plik `export_plain.json` z metadanymi oraz wyeksportowanymi wpisami. |
| `TC020` | Walidacja pustego hasła podczas importu zaszyfrowanej kopii | Sejf jest odblokowany; na dysku znajduje się plik `backup.enc.json`. | 1. Kliknij `"Import"`, wybierz `backup.enc.json` i opcję `"Encrypted Backup (.json)"`.<br>2. Pozostaw puste pole hasła i naciśnij `"Import"`. | Okno dialogowe pozostaje otwarte i wyświetla komunikat o wymaganym haśle deszyfrującym. |
| `TC021` | Odrzucenie błędnego hasła podczas importu zaszyfrowanej kopii | Sejf jest odblokowany; na dysku znajduje się plik `backup.enc.json`. | 1. Kliknij `"Import"`, wybierz `backup.enc.json` i opcję `"Encrypted Backup (.json)"`.<br>2. Wpisz błędne hasło i naciśnij `"Import"`. | Okno dialogowe pozostaje otwarte i wyświetla komunikat o błędnym haśle lub uszkodzonym pliku kopii. |
| `TC022` | Poprawny import zaszyfrowanej kopii zapasowej JSON | Sejf jest odblokowany; na dysku znajduje się plik `backup.enc.json`. | 1. Kliknij `"Import"`, wybierz `backup.enc.json` i opcję `"Encrypted Backup (.json)"`.<br>2. Wpisz poprawne hasło eksportu i naciśnij `"Import"`. | Wpisy z kopii zapasowej zostają zaimportowane do sejfu (z pominięciem duplikatów ID) i zapisane na dysku. |
| `TC023` | Zablokowanie sejfu przyciskiem `"Lock Passwords"` | Sejf jest odblokowany i widoczne jest okno główne. | 1. Naciśnij przycisk `"Lock Passwords"` na górnym pasku okna głównego. | Okno główne zostaje zamknięte, sesja sejfu wyczyszczona z pamięci, a aplikacja wraca do ekranu logowania. |

---

## Project Structure

```text
TIJO/
├── core/                           # Business & cryptographic domain logic (Pure Python)
│   ├── crypto.py                   # Argon2id KDF & AES-256-GCM engine
│   ├── models.py                   # Data models (Entry, Category, VaultPayload)
│   ├── validator.py                # Password entropy & rule evaluation
│   ├── generator.py                # Cryptographically secure password generator
│   └── exceptions.py               # Custom domain exceptions
│
├── storage/                        # Persistence & export layer
│   ├── interfaces.py               # Repository and exporter interfaces
│   ├── repository.py               # Vault persistence with atomic file writes
│   └── exporter.py                 # Encrypted & Plaintext JSON export/import
│
├── ui/                             # PyQt6 desktop user interface
│   ├── app.py                      # Application bootstrap & entry point
│   ├── state.py                    # Session state manager
│   ├── views/                      # Main window, login screen, and dialogs
│   ├── widgets/                    # Custom UI components
│   ├── services/                   # Clipboard and asset services
│   └── resources/                  # Stylesheets and icons
│
├── docs/                           # Project documentation
│   └── MANUAL_TEST_CASES.md        # Detailed manual test cases (TC001-TC023)
│
├── tests/                          # Automated test suite
│   ├── unit/                       # Unit tests (crypto, validator, generator, models, path_resolver, services)
│   └── integration/                # Integration tests (vault workflow, export/import, UI integration)
│
├── PasswordManager.spec            # PyInstaller build specification
├── requirements.txt                # Runtime dependencies
├── requirements-dev.txt            # Development & build dependencies
└── main.py                         # Application entry point
```

---

## License

This project is licensed under the MIT License.
