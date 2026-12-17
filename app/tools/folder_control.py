import ctypes
import os
import re
from pathlib import Path


class FolderControl:
    IGNORED_DIRECTORY_NAMES = {
        ".cache",
        ".codex",
        ".git",
        ".vscode",
        ".venv",
        "appdata",
        "$recycle.bin",
        "node_modules",
        "program files",
        "program files (x86)",
        "programdata",
        "system volume information",
        "windows",
    }
    MAX_DISPLAYED_RESULTS = 50

    def __init__(self):
        self.home = Path.home()
        self.folders = {
            "desktop": self.home / "Desktop",
            "documents": self.home / "Documents",
            "downloads": self.home / "Downloads",
            "pictures": self.home / "Pictures",
            "music": self.home / "Music",
            "videos": self.home / "Videos",
        }
        self.drives = {
            "c drive": Path("C:\\"),
            "d drive": Path("D:\\"),
            "e drive": Path("E:\\"),
        }

    def open_folder(self, folder_name):
        folder_name = folder_name.strip()
        folder_key = folder_name.casefold()

        if folder_key in self.drives:
            path = self.drives[folder_key]
        elif folder_key in self.folders:
            path = self.folders[folder_key]
        else:
            path = Path(folder_name).expanduser()
            if not path.is_absolute() or not path.is_dir():
                matches = self.search_folders(folder_name)
                if not matches:
                    return f"I couldn't find the folder {folder_name}."
                if len(matches) > 1:
                    return (
                        "I found multiple matching folders:\n"
                        + "\n".join(
                            f"{index}. {item}"
                            for index, item in enumerate(matches, 1)
                        )
                        + "\nPlease provide the exact path."
                    )
                path = Path(matches[0])

        if not path.exists():
            return f"The folder {folder_name} does not exist."
        if not path.is_dir():
            return f"The path {folder_name} is not a folder."

        try:
            os.startfile(str(path))
            return f"Opening {folder_name}."
        except Exception as error:
            return f"Could not open the folder: {error}"

    def search_folders(self, folder_name):
        folder_name = folder_name.casefold().strip()
        if not folder_name:
            return []

        matches = []
        for drive in self._available_drive_paths():
            for root, directories, _filenames in os.walk(
                drive,
                onerror=lambda _error: None,
                followlinks=False,
            ):
                directories[:] = [
                    directory
                    for directory in directories
                    if directory.casefold() not in self.IGNORED_DIRECTORY_NAMES
                ]
                for directory in directories:
                    if folder_name in directory.casefold():
                        matches.append(str(Path(root) / directory))
                        if len(matches) >= 50:
                            return matches
        return matches

    def search_files(self, search_term, search_location=None):
        search_term = search_term.lower().strip()
        if not search_term:
            return []

        if search_location is None:
            search_paths = self._available_drive_paths()
        else:
            search_location = search_location.strip()
            location_key = search_location.casefold()
            if location_key in self.folders:
                search_paths = [self.folders[location_key]]
            elif location_key in self.drives:
                search_paths = [self.drives[location_key]]
            else:
                location_path = Path(search_location).expanduser()
                if not location_path.is_dir():
                    return []
                search_paths = [location_path]

        compact_term = re.sub(r"[^a-z0-9]+", "", search_term)
        term_tokens = set(re.findall(r"[a-z0-9]+", search_term))
        matches = set()

        for search_path in search_paths:
            if not search_path.is_dir():
                continue
            for root, directories, filenames in os.walk(
                search_path,
                onerror=lambda _error: None,
            ):
                directories[:] = [
                    directory
                    for directory in directories
                    if directory.casefold() not in self.IGNORED_DIRECTORY_NAMES
                ]
                for filename in filenames:
                    compact_name = re.sub(
                        r"[^a-z0-9]+",
                        "",
                        filename.lower(),
                    )
                    filename_tokens = set(
                        re.findall(r"[a-z0-9]+", filename.lower())
                    )
                    if compact_term in compact_name or term_tokens.issubset(
                        filename_tokens
                    ):
                        matches.add(str(Path(root) / filename))

        def relevance(file_path):
            filename = Path(file_path).name.casefold()
            compact_filename = re.sub(r"[^a-z0-9]+", "", filename)
            filename_stem = Path(filename).stem
            search_stem = Path(search_term).stem

            if filename == search_term or compact_filename == compact_term:
                rank = 0
            elif filename_stem == search_stem:
                rank = 1
            elif compact_filename.startswith(compact_term):
                rank = 2
            else:
                rank = 3

            return rank, filename, file_path.casefold()

        return sorted(matches, key=relevance)

    @staticmethod
    def _available_drive_paths():
        if os.name != "nt":
            return []

        try:
            drive_mask = ctypes.windll.kernel32.GetLogicalDrives()
        except (AttributeError, OSError):
            return []

        drive_paths = []
        for index in range(26):
            if drive_mask & (1 << index):
                drive_path = Path(f"{chr(index + 65)}:\\")
                if drive_path.is_dir():
                    drive_paths.append(drive_path)
        return drive_paths

    def _print_results(self, results):
        print("\nMatching files:")
        displayed_results = results[: self.MAX_DISPLAYED_RESULTS]
        for index, file in enumerate(displayed_results, 1):
            print(f"{index}. {file}")
        if len(results) > len(displayed_results):
            print(
                f"Showing the first {len(displayed_results)} of "
                f"{len(results)} matches. Refine the search to see fewer results."
            )
        return displayed_results

    def open_file(self, file_path):
        path = Path(file_path)
        if not path.exists() or not path.is_file():
            return "That file does not exist."

        try:
            os.startfile(str(path))
            return f"Opening {path.name}."
        except Exception as error:
            return f"Could not open the file: {error}"


if __name__ == "__main__":
    folder_control = FolderControl()
    while True:
        print("\nDexter File Manager")
        print("1. Open a folder")
        print("2. Search for files")
        print("3. Search for and open a file")
        print("4. Exit")
        try:
            choice = input("Choose an option: ").strip()
        except EOFError:
            break

        if choice == "1":
            folder = input("Which folder should I open? ")
            print(folder_control.open_folder(folder))
        elif choice == "2":
            term = input("Enter filename or keywords: ")
            results = folder_control.search_files(term)
            if results:
                folder_control._print_results(results)
            else:
                print("No matching files found.")
        elif choice == "3":
            term = input("Enter filename or keywords: ")
            results = folder_control.search_files(term)
            if not results:
                print("No matching files found.")
                continue
            displayed_results = folder_control._print_results(results)
            selected = input("\nEnter file number to open (or 0 to cancel): ")
            if selected.isdigit():
                number = int(selected)
                if 1 <= number <= len(displayed_results):
                    print(folder_control.open_file(displayed_results[number - 1]))
                elif number != 0:
                    print("Invalid file number.")
        elif choice == "4":
            print("Dexter File Manager closed.")
            break
        else:
            print("Invalid option.")
