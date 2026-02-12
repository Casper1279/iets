import json
import os
from typing import List, Optional

DATA_FILE = "data.json"


class Task:
    def __init__(self, title: str, description: str = "", done: bool = False):
        self.title = title
        self.description = description
        self.done = done

    def mark_done(self):
        self.done = True

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "description": self.description,
            "done": self.done,
        }

    @staticmethod
    def from_dict(data: dict) -> "Task":
        return Task(
            title=data.get("title", ""),
            description=data.get("description", ""),
            done=data.get("done", False),
        )

    def __str__(self):
        status = "✔" if self.done else "✘"
        return f"[{status}] {self.title} - {self.description}"


class Project:
    def __init__(self, name: str):
        self.name = name
        self.tasks: List[Task] = []

    def add_task(self, task: Task):
        self.tasks.append(task)

    def remove_task(self, index: int):
        if 0 <= index < len(self.tasks):
            del self.tasks[index]

    def list_tasks(self):
        if not self.tasks:
            print("Geen taken in dit project.")
            return
        for i, task in enumerate(self.tasks, start=1):
            print(f"{i}. {task}")

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "tasks": [t.to_dict() for t in self.tasks],
        }

    @staticmethod
    def from_dict(data: dict) -> "Project":
        project = Project(name=data.get("name", "Onbekend project"))
        for t_data in data.get("tasks", []):
            project.add_task(Task.from_dict(t_data))
        return project

    def __str__(self):
        return f"Project: {self.name} ({len(self.tasks)} taken)"


class DataStore:
    def __init__(self, filename: str):
        self.filename = filename

    def load_projects(self) -> List[Project]:
        if not os.path.exists(self.filename):
            return []
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError):
            return []

        projects = []
        for p_data in data.get("projects", []):
            projects.append(Project.from_dict(p_data))
        return projects

    def save_projects(self, projects: List[Project]):
        data = {
            "projects": [p.to_dict() for p in projects]
        }
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
        except OSError as e:
            print(f"Fout bij opslaan van data: {e}")


class App:
    def __init__(self):
        self.store = DataStore(DATA_FILE)
        self.projects: List[Project] = self.store.load_projects()

    def run(self):
        while True:
            print("\n=== Project & Task Manager ===")
            print("1. Project aanmaken")
            print("2. Projecten bekijken")
            print("3. Project verwijderen")
            print("4. Taken beheren in een project")
            print("5. Opslaan")
            print("6. Stoppen")

            choice = input("Maak een keuze: ").strip()

            if choice == "1":
                self.create_project()
            elif choice == "2":
                self.list_projects()
            elif choice == "3":
                self.delete_project()
            elif choice == "4":
                self.manage_tasks()
            elif choice == "5":
                self.save()
            elif choice == "6":
                self.exit_app()
                break
            else:
                print("Ongeldige keuze.")

    # ---- Project functionaliteit ----

    def create_project(self):
        name = input("Naam van het project: ").strip()
        if not name:
            print("Projectnaam mag niet leeg zijn.")
            return
        self.projects.append(Project(name))
        print(f"Project '{name}' aangemaakt.")

    def list_projects(self):
        if not self.projects:
            print("Geen projecten gevonden.")
            return
        for i, project in enumerate(self.projects, start=1):
            print(f"{i}. {project}")

    def select_project(self) -> Optional[Project]:
        self.list_projects()
        if not self.projects:
            return None
        try:
            index = int(input("Kies een projectnummer: ")) - 1
        except ValueError:
            print("Voer een geldig nummer in.")
            return None

        if 0 <= index < len(self.projects):
            return self.projects[index]
        print("Ongeldige keuze.")
        return None

    def delete_project(self):
        self.list_projects()
        if not self.projects:
            return
        try:
            index = int(input("Welk project verwijderen? ")) - 1
        except ValueError:
            print("Voer een geldig nummer in.")
            return
        if 0 <= index < len(self.projects):
            removed = self.projects[index].name
            del self.projects[index]
            print(f"Project '{removed}' verwijderd.")
        else:
            print("Ongeldige keuze.")

    # ---- Taken functionaliteit ----

    def manage_tasks(self):
        project = self.select_project()
        if not project:
            return

        while True:
            print(f"\n--- Taken in project '{project.name}' ---")
            print("1. Taak toevoegen")
            print("2. Taken bekijken")
            print("3. Taak afronden")
            print("4. Taak verwijderen")
            print("5. Terug")

            choice = input("Maak een keuze: ").strip()

            if choice == "1":
                self.add_task_to_project(project)
            elif choice == "2":
                project.list_tasks()
            elif choice == "3":
                self.complete_task_in_project(project)
            elif choice == "4":
                self.delete_task_in_project(project)
            elif choice == "5":
                break
            else:
                print("Ongeldige keuze.")

    def add_task_to_project(self, project: Project):
        title = input("Titel van de taak: ").strip()
        if not title:
            print("Titel mag niet leeg zijn.")
            return
        desc = input("Beschrijving: ").strip()
        project.add_task(Task(title, desc))
        print("Taak toegevoegd.")

    def complete_task_in_project(self, project: Project):
        project.list_tasks()
        if not project.tasks:
            return
        try:
            idx = int(input("Welke taak afronden? ")) - 1
        except ValueError:
            print("Voer een geldig nummer in.")
            return
        if 0 <= idx < len(project.tasks):
            project.tasks[idx].mark_done()
            print("Taak afgerond.")
        else:
            print("Ongeldige keuze.")

    def delete_task_in_project(self, project: Project):
        project.list_tasks()
        if not project.tasks:
            return
        try:
            idx = int(input("Welke taak verwijderen? ")) - 1
        except ValueError:
            print("Voer een geldig nummer in.")
            return
        if 0 <= idx < len(project.tasks):
            removed = project.tasks[idx].title
            project.remove_task(idx)
            print(f"Taak '{removed}' verwijderd.")
        else:
            print("Ongeldige keuze.")

    # ---- Opslaan & afsluiten ----

    def save(self):
        self.store.save_projects(self.projects)
        print("Projecten en taken opgeslagen.")

    def exit_app(self):
        choice = input("Wil je eerst opslaan? (j/n): ").strip().lower()
        if choice == "j":
            self.save()
        print("Tot ziens!")


if __name__ == "__main__":
    App().run()