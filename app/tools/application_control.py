import json
import os
import re
import subprocess
from difflib import get_close_matches
from pathlib import Path


class ApplicationControl:
    SHORTCUT_SUFFIXES = {".lnk", ".url"}
    NAME_ALIASES = {
        "chrome": ("chrome",),
        "vscode": ("vscode", "visualstudiocode"),
        "visualstudiocode": ("vscode", "visualstudiocode"),
        "fileexplorer": ("fileexplorer", "explorer"),
        "blcmediaplayer": ("vlcmediaplayer",),
        "helcmediaplayer": ("vlcmediaplayer",),
    }
    EXCLUDED_NAME_PARTS = ("uninstall", "uninstaller")

    def __init__(self):
        self.applications = {}
        self.application_ids = {}
        self.discover_applications()

    @staticmethod
    def _normalize(name):
        return re.sub(r"[^a-z0-9]+", "", name.lower())

    def _search_roots(self):
        home = Path.home()
        program_data = Path(os.environ.get("ProgramData", r"C:\ProgramData"))
        public = Path(os.environ.get("PUBLIC", r"C:\Users\Public"))
        return (
            home / "AppData" / "Roaming" / "Microsoft" / "Windows"
            / "Start Menu" / "Programs",
            program_data / "Microsoft" / "Windows" / "Start Menu" / "Programs",
            home / "Desktop",
            public / "Desktop",
        )

    def _discover_applications(self):
        applications = {}
        for root in self._search_roots():
            if not root.is_dir():
                continue
            try:
                for shortcut in root.rglob("*"):
                    if not shortcut.is_file() or shortcut.suffix.lower() not in self.SHORTCUT_SUFFIXES:
                        continue
                    name = shortcut.stem.strip()
                    normalized_name = self._normalize(name)
                    if not normalized_name or any(
                        part in normalized_name for part in self.EXCLUDED_NAME_PARTS
                    ):
                        continue
                    applications.setdefault(name, shortcut)
            except OSError:
                # Continue scanning the other roots if one location is inaccessible.
                continue

        # File Explorer is a Windows shell application and may not have a shortcut
        # in the Start Menu or Desktop folders.
        if not any(
            "explorer" in self._normalize(name) for name in applications
        ):
            windows_directory = Path(os.environ.get("WINDIR", r"C:\Windows"))
            applications["File Explorer"] = windows_directory / "explorer.exe"

        return applications

    def discover_applications(self):
        self.applications = self._discover_applications()
        self.application_ids = {}
        self._add_windows_start_apps()
        return sorted(self.applications, key=str.casefold)

    def _add_windows_start_apps(self):
        if os.name != "nt":
            return

        command = "Get-StartApps | Select-Object Name, AppID | ConvertTo-Json -Compress"
        try:
            result = subprocess.run(
                ["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=15,
                check=True,
            )
            start_apps = json.loads(result.stdout or "[]")
        except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
            return

        if isinstance(start_apps, dict):
            start_apps = [start_apps]

        for app in start_apps:
            name = str(app.get("Name", "")).strip()
            app_id = str(app.get("AppID", "")).strip()
            if not name or not app_id:
                continue

            if "!" in app_id:
                self.application_ids[name] = app_id
                self.applications.setdefault(name, Path(f"shell:AppsFolder\\{app_id}"))
            else:
                app_path = Path(app_id)
                if app_path.is_file():
                    self.applications.setdefault(name, app_path)

    def list_applications(self):
        names = self.discover_applications()
        if not names:
            print("No applications were found in the Start Menu or Desktop.")
            return []

        print("Applications Dexter found:")
        for name in names:
            print(f"- {name}")
        return names

    def _find_application(self, app_name):
        normalized_query = self._normalize(app_name)
        normalized_names = {
            self._normalize(name): name for name in self.applications
        }

        exact_match = normalized_names.get(normalized_query)
        if exact_match:
            return exact_match

        aliases = self.NAME_ALIASES.get(normalized_query, ())
        for alias in aliases:
            if alias in normalized_names:
                return normalized_names[alias]

        alias_matches = [
            name
            for name in self.applications
            if any(alias in self._normalize(name) for alias in aliases)
        ]
        if len(alias_matches) == 1:
            return alias_matches[0]

        partial_matches = [
            name
            for name in self.applications
            if normalized_query in self._normalize(name)
        ]
        if len(partial_matches) == 1:
            return partial_matches[0]

        return None

    def open_application(self, app_name):
        app_name = app_name.strip()
        matched_app = self._find_application(app_name)
        if matched_app is not None:
            shortcut = self.applications[matched_app]
            try:
                if matched_app in self.application_ids:
                    subprocess.Popen(
                        [
                            "explorer.exe",
                            f"shell:AppsFolder\\{self.application_ids[matched_app]}",
                        ]
                    )
                    return f"Opening {matched_app}."
                os.startfile(str(shortcut))
                return f"Opening {matched_app}."
            except Exception as error:
                return f"Could not open {matched_app}: {error}"

        matches = get_close_matches(
            app_name,
            self.applications,
            n=1,
            cutoff=0.75,
        )
        if matches:
            return (
                f"I couldn't find an exact match for {app_name}. "
                f"Did you mean {matches[0]}?"
            )

        return (
            f"I couldn't find {app_name}. "
            "You can ask me to list your applications."
        )


if __name__ == "__main__":
    computer = ApplicationControl()
    computer.list_applications()
    while True:
        app_name = input("\nWhich application should I open? ")
        if app_name.lower().strip() == "exit":
            break
        print(computer.open_application(app_name))
