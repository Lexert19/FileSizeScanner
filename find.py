import os
import sys
import datetime

def find_large_items_in_user_profile(admin_user_name: str, min_size_gb: float) -> None:
    """
    Funkcja odpowiednik Find-LargeItemsInUserProfile z PowerShell.
    Przeszukuje profil użytkownika w poszukiwaniu folderów i plików
    o rozmiarze >= min_size_gb.
    """
    profile_path = os.path.join("C:\\Users", admin_user_name)
    min_size_bytes = min_size_gb * (1024 ** 3)

    # Sprawdzenie czy ścieżka profilu istnieje
    if not os.path.isdir(profile_path):
        print(f"BŁĄD: Ścieżka profilu użytkownika '{profile_path}' nie istnieje lub nie jest dostępna. "
              f"Sprawdź nazwę użytkownika i uprawnienia.")
        return

    print(f"Rozpoczynanie skanowania profilu użytkownika '{admin_user_name}' pod kątem elementów > {min_size_gb} GB. "
          f"Czas startu: {datetime.datetime.now()}")
    print(f"Docelowa ścieżka: {profile_path}\n")
    print("--- Skanowanie folderów ---")

    # Zbieranie wszystkich plików i ich rozmiarów
    all_files = []          # lista krotek (ścieżka, rozmiar)
    folder_sizes = {}       # słownik {ścieżka_folderu: całkowity_rozmiar_w_bajtach}

    # Funkcja obsługi błędów dla os.walk (kontynuuj przy braku dostępu)
    def onerror(err):
        # ignoruj błędy dostępu (działaj jak -ErrorAction SilentlyContinue)
        pass

    # Przejście przez wszystkie katalogi i pliki
    for root, dirs, files in os.walk(profile_path, onerror=onerror):
        for file in files:
            file_path = os.path.join(root, file)
            try:
                size = os.path.getsize(file_path)
            except OSError:
                # plik niedostępny – pomiń
                continue
            all_files.append((file_path, size))

    # Obliczanie rozmiarów folderów (rekurencyjnie, sumując pliki wewnątrz)
    for file_path, size in all_files:
        # dodaj rozmiar pliku do każdego nadrzędnego folderu (włącznie z bezpośrednim)
        parent = os.path.dirname(file_path)
        while parent and parent.startswith(profile_path):
            folder_sizes[parent] = folder_sizes.get(parent, 0) + size
            parent = os.path.dirname(parent)

    # Wyświetlenie folderów spełniających kryterium
    # (sortowanie wg ścieżki dla powtarzalności – opcjonalne)
    for folder_path, total_size in sorted(folder_sizes.items()):
        if total_size >= min_size_bytes:
            size_gb = total_size / (1024 ** 3)
            print(f"FOLDER: {folder_path} - Rozmiar: {size_gb:.2f} GB")

    print("\n--- Skanowanie pojedynczych plików ---")
    for file_path, size in sorted(all_files):
        if size >= min_size_bytes:
            size_gb = size / (1024 ** 3)
            print(f"PLIK:   {file_path} - Rozmiar: {size_gb:.2f} GB")

    print(f"\nSkanowanie zakończone. Czas zakończenia: {datetime.datetime.now()}")


if __name__ == "__main__":
    # Parametry wejściowe (takie jak w PowerShell)
    target_user = "admin"
    min_size_gb = 1

    # Folder docelowy dla raportu
    report_folder = "C:\\Temp"
    if not os.path.exists(report_folder):
        os.makedirs(report_folder)

    # Nazwa pliku z sygnaturą czasową
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(report_folder,
                               f"LargeItemsReport_{target_user}_{min_size_gb}GB_{timestamp}.txt")

    # Przekierowanie standardowego wyjścia do pliku (tak jak Out-File w PowerShell)
    with open(output_file, "w", encoding="utf-8") as f:
        original_stdout = sys.stdout
        sys.stdout = f
        find_large_items_in_user_profile(target_user, min_size_gb)
        sys.stdout = original_stdout

    print(f"Skanowanie zakończone. Raport został zapisany pod adresem: {output_file}")