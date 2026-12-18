# Przypadki Testowe dla Testera Manualnego

---

### TC001
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC001</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Inicjalizacja nowego sejfu z poprawnym hasłem głównym</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Brak pliku sejfu na dysku; widoczne okno <code>Password Manager - Welcome</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Wpisz <code>StrongMaster#2026!</code> w polu <code>"Enter password"</code>.<br>2. Wpisz <code>StrongMaster#2026!</code> w polu <code>"Confirm password"</code>.<br>3. Naciśnij przycisk <code>"Create Vault"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Zaszyfrowany plik sejfu zostaje utworzony na dysku, a aplikacja otwiera okno główne.</td></tr>
</table>

---

### TC002
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC002</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Walidacja niezgodności haseł przy tworzeniu sejfu</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Brak pliku sejfu na dysku; widoczne okno <code>Password Manager - Welcome</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Wpisz <code>StrongMaster#2026!</code> w polu <code>"Enter password"</code>.<br>2. Wpisz <code>InneHaslo#2026!</code> w polu <code>"Confirm password"</code>.<br>3. Naciśnij przycisk <code>"Create Vault"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Sejf nie zostaje utworzony, a aplikacja wyświetla komunikat <code>"Passwords do not match."</code>.</td></tr>
</table>

---

### TC003
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC003</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Podgląd i ukrywanie hasła ikoną oka w oknie logowania</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Na dysku istnieje sejf; widoczne okno <code>Password Manager - Unlock</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Wpisz <code>TestHaslo123</code> w polu <code>"Password"</code>.<br>2. Kliknij ikonę oka w polu <code>"Password"</code>.<br>3. Kliknij ikonę oka ponownie.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Po kroku 2 znaki hasła stają się widoczne, a po kroku 3 zostają ponownie zamaskowane kropkami.</td></tr>
</table>

---

### TC004
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC004</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Próba odblokowania sejfu błędnym hasłem głównym</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Na dysku istnieje sejf; widoczne okno <code>Password Manager - Unlock</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Wpisz błędne hasło <code>ZleHaslo123!</code> w polu <code>"Password"</code>.<br>2. Naciśnij przycisk <code>"Unlock Passwords"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Sejf pozostaje zablokowany, a okno wyświetla komunikat o niepoprawnym haśle głównym.</td></tr>
</table>

---

### TC005
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC005</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Poprawne odblokowanie istniejącego sejfu</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Na dysku istnieje sejf; widoczne okno <code>Password Manager - Unlock</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Wpisz poprawne hasło główne w polu <code>"Password"</code>.<br>2. Naciśnij przycisk <code>"Unlock Passwords"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Sejf zostaje odszyfrowany i otwiera się okno główne z zapisanymi wpisami.</td></tr>
</table>

---

### TC006
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC006</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Walidacja pustych pól obowiązkowych przy dodawaniu wpisu</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany; otwarto okno dialogowe <code>"Add New Password"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Pozostaw puste pola <code>Title</code>, <code>Username / Email</code> oraz <code>Password</code>.<br>2. Naciśnij przycisk <code>"Save"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Okno dialogowe nie zamyka się, wymagane pole zostaje oznaczone błędem, a wpis nie jest dodawany.</td></tr>
</table>

---

### TC007
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC007</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Wykrywanie słabego hasła słownikowego na pasku siły hasła</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Otwarte okno dialogowe <code>"Add New Password"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Wpisz <code>password</code> w polu hasła.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Pasek <code>StrengthBar</code> wskazuje najniższy poziom siły i wyświetla ostrzeżenie o popularnym haśle słownikowym.</td></tr>
</table>

---

### TC008
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC008</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Wykrywanie sekwencji klawiaturowej w długim haśle</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Otwarte okno dialogowe <code>"Add New Password"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Wpisz 18-znakowe hasło <code>Kx9!Qwerty@2Mz7#Lp</code> w polu hasła.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Walidator wykrywa fragment sekwencji klawiaturowej i wyświetla komunikat ostrzegawczy mimo dużej długości hasła.</td></tr>
</table>

---

### TC009
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC009</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Ocena silnego, losowego hasła na pasku siły hasła</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Otwarte okno dialogowe <code>"Add New Password"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Wpisz <code>Kx9!Mz2@Pt7#Qr4$</code> w polu hasła.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Pasek <code>StrengthBar</code> wypełnia się w pełni i wskazuje najwyższy poziom siły hasła bez ostrzeżeń o wzorcach.</td></tr>
</table>

---

### TC010
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC010</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Wygenerowanie hasła przyciskiem <code>"Generate"</code> i dodanie wpisu</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Otwarte okno dialogowe <code>"Add New Password"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Wpisz <code>Bank Millenium</code> w polu <code>Title</code> i <code>jan.kowalski</code> w <code>Username / Email</code>.<br>2. Wybierz kategorię <code>Finance</code>.<br>3. Naciśnij przycisk <code>"Generate"</code>.<br>4. Naciśnij przycisk <code>"Save"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Pole hasła wypełnia się losowym, silnym hasłem, okno zamyka się po zapisie, a karta <code>Bank Millenium</code> pojawia się w kategorii <code>Finance</code>.</td></tr>
</table>

---

### TC011
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC011</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Filtrowanie wpisów po kategorii w pasku bocznym</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany i zawiera wpisy w różnych kategoriach (m.in. <code>Finance</code> i <code>Work</code>).</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Kliknij kategorię <code>Finance</code> w lewym pasku bocznym.<br>2. Kliknij kategorię <code>All</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Po kroku 1 widoczne są wyłącznie wpisy z kategorii <code>Finance</code>, a po kroku 2 ponownie cała lista wpisów.</td></tr>
</table>

---

### TC012
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC012</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Wyszukiwanie wpisów po tytule</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany i zawiera co najmniej 2 wpisy o różnych tytułach (np. <code>GitHub</code> i <code>Bank</code>).</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Wpisz <code>Git</code> w polu <code>"Search by title..."</code>.<br>2. Wyczyść pole wyszukiwania.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Po kroku 1 widoczny jest tylko pasujący wpis <code>GitHub</code>, a po kroku 2 wracają wszystkie wpisy.</td></tr>
</table>

---

### TC013
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC013</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Edycja istniejącego wpisu i zapis zmian na dysku</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany i zawiera wybrany wpis testowy.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Kliknij ikonę edycji na karcie wpisu.<br>2. Zmień hasło na <code>ZmienioneHaslo#2026!</code> i naciśnij <code>"Save"</code>.<br>3. Zablokuj sejf i odblokuj go ponownie.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Po ponownym otwarciu sejfu wpis zawiera zaktualizowane hasło <code>ZmienioneHaslo#2026!</code>.</td></tr>
</table>

---

### TC014
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC014</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Kopiowanie hasła do schowka i automatyczne czyszczenie po 30 sekundach</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany; widoczna karta wpisu z przyciskiem kopiowania hasła.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Naciśnij przycisk kopiowania hasła na karcie wpisu.<br>2. Wklej schowek (<code>Ctrl+V</code>) do notatnika.<br>3. Odczekaj 30 sekund i ponownie wklej (<code>Ctrl+V</code>).</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">W kroku 2 wkleja się skopiowane hasło, a po 30 sekundach schowek systemowy jest pusty.</td></tr>
</table>

---

### TC015
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC015</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Anulowanie usuwania wpisu przyciskiem <code>"No"</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany i zawiera wpis testowy.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Naciśnij ikonę usuwania na karcie wpisu.<br>2. W oknie potwierdzenia <code>"Delete Password"</code> naciśnij <code>"No"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Okno dialogowe zamyka się, a wpis pozostaje na liście bez zmian.</td></tr>
</table>

---

### TC016
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC016</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Trwałe usunięcie wpisu przyciskiem <code>"Yes"</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany i zawiera wpis testowy.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Naciśnij ikonę usuwania na karcie wpisu.<br>2. W oknie potwierdzenia <code>"Delete Password"</code> naciśnij <code>"Yes"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Wpis znika z listy, licznik kategorii aktualizuje się, a usunięcie jest trwale zapisane w pliku sejfu.</td></tr>
</table>

---

### TC017
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC017</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Eksport do zaszyfrowanej kopii zapasowej JSON</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany i zawiera co najmniej 1 wpis.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Kliknij <code>"Export"</code> i wybierz <code>"Encrypted Backup (.json) - Recommended"</code>.<br>2. Wskaż ścieżkę <code>backup.enc.json</code> przyciskiem <code>"Browse..."</code>.<br>3. Wpisz hasło eksportu w obu polach i naciśnij <code>"Export"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Powstaje plik <code>backup.enc.json</code> zawierający wyłącznie metadane (<code>Argon2id</code>, <code>AES-256-GCM</code>) i zaszyfrowane bajty bez jawnych haseł.</td></tr>
</table>

---

### TC018
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC018</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Anulowanie eksportu nieszyfrowanego JSON po ostrzeżeniu</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany i zawiera co najmniej 1 wpis.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Kliknij <code>"Export"</code> i wybierz <code>"Plaintext JSON (.json) - Unencrypted"</code>.<br>2. Wskaż ścieżkę docelową i naciśnij <code>"Export"</code>.<br>3. W oknie ostrzeżenia bezpieczeństwa kliknij <code>"No"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Eksport zostaje przerwany i żaden plik z jawnymi hasłami nie powstaje na dysku.</td></tr>
</table>

---

### TC019
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC019</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Eksport do nieszyfrowanego pliku JSON po potwierdzeniu</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany i zawiera co najmniej 1 wpis.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Kliknij <code>"Export"</code> i wybierz <code>"Plaintext JSON (.json) - Unencrypted"</code>.<br>2. Wskaż ścieżkę <code>export_plain.json</code> i naciśnij <code>"Export"</code>.<br>3. W oknie ostrzeżenia bezpieczeństwa kliknij <code>"Yes"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Na dysku powstaje czytelny plik <code>export_plain.json</code> z metadanymi oraz wyeksportowanymi wpisami.</td></tr>
</table>

---

### TC020
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC020</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Walidacja pustego hasła podczas importu zaszyfrowanej kopii</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany; na dysku znajduje się plik <code>backup.enc.json</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Kliknij <code>"Import"</code>, wybierz <code>backup.enc.json</code> i opcję <code>"Encrypted Backup (.json)"</code>.<br>2. Pozostaw puste pole hasła i naciśnij <code>"Import"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Okno dialogowe pozostaje otwarte i wyświetla komunikat o wymaganym haśle deszyfrującym.</td></tr>
</table>

---

### TC021
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC021</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Odrzucenie błędnego hasła podczas importu zaszyfrowanej kopii</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany; na dysku znajduje się plik <code>backup.enc.json</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Kliknij <code>"Import"</code>, wybierz <code>backup.enc.json</code> i opcję <code>"Encrypted Backup (.json)"</code>.<br>2. Wpisz błędne hasło i naciśnij <code>"Import"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Okno dialogowe pozostaje otwarte i wyświetla komunikat o błędnym haśle lub uszkodzonym pliku kopii.</td></tr>
</table>

---

### TC022
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC022</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Poprawny import zaszyfrowanej kopii zapasowej JSON</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany; na dysku znajduje się plik <code>backup.enc.json</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Kliknij <code>"Import"</code>, wybierz <code>backup.enc.json</code> i opcję <code>"Encrypted Backup (.json)"</code>.<br>2. Wpisz poprawne hasło eksportu i naciśnij <code>"Import"</code>.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Wpisy z kopii zapasowej zostają zaimportowane do sejfu (z pominięciem duplikatów ID) i zapisane na dysku.</td></tr>
</table>

---

### TC023
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; width: 100%; border: 1px solid #888;">
  <tr><td style="border: 1px solid #888; width: 22%;"><b>ID</b></td><td style="border: 1px solid #888;"><code>TC023</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Tytuł</b></td><td style="border: 1px solid #888;">Zablokowanie sejfu przyciskiem <code>"Lock Passwords"</code></td></tr>
  <tr><td style="border: 1px solid #888;"><b>Warunki początkowe</b></td><td style="border: 1px solid #888;">Sejf jest odblokowany i widoczne jest okno główne.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Kroki testowe</b></td><td style="border: 1px solid #888;">1. Naciśnij przycisk <code>"Lock Passwords"</code> na górnym pasku okna głównego.</td></tr>
  <tr><td style="border: 1px solid #888;"><b>Oczekiwany rezultat</b></td><td style="border: 1px solid #888;">Okno główne zostaje zamknięte, sesja sejfu wyczyszczona z pamięci, a aplikacja wraca do ekranu logowania.</td></tr>
</table>
