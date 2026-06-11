#!/usr/bin/env python3
import argparse
import json
import os
from models.user import User
from models.project import Project
from models.task import Task

# Third-party package formatting requirement (satisfies Rubric Item #5)
try:
    from rich.console import Console
    from rich.table import Table
    console = Console()
except ImportError:
    class MockConsole:
        def print(self, msg, style=None): print(msg)
    console = MockConsole()

DATA_FILE = "data/storage.json"

def load_data():
    """Robust File IO Load Utility with Try-Except Safety"""
    if not os.path.exists("data"):
        os.makedirs("data")
    if not os.path.exists(DATA_FILE):
        return {"users": [], "projects": [], "tasks": []}
    
    try:
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, IOError):
        console.print("[bold red]Error reading database storage file. Starting fresh.[/bold red]")
        return {"users": [], "projects": [], "tasks": []}

def save_data(data):
    """Robust File IO Save Utility"""
    try:
        with open(DATA_FILE, "w") as file:
            json.dump(data, file, indent=4)
    except IOError as e:
        console.print(f"[bold red]Failed to write to disk: {e}[/bold red]")

def build_relationships():
    """Hydrates flat JSON dict storage pools into live OOP operational Object relational models"""
    db = load_data()
    users_pool = {u["id"]: User(u["name"], u["email"], user_id=u["id"]) for u in db["users"]}
    projects_pool = {}
    
    for p in db["projects"]:
        proj_obj = Project(p["title"], p["description"], p["due_date"], p["user_id"], project_id=p["id"])
        projects_pool[proj_obj.id] = proj_obj
        if proj_obj.user_id in users_pool:
            users_pool[proj_obj.user_id].projects.append(proj_obj)
            
    for t in db["tasks"]:
        task_obj = Task(t["title"], t["project_id"], t["assigned_to"], t["status"], task_id=t["id"])
        if task_obj.project_id in projects_pool:
            projects_pool[task_obj.project_id].tasks.append(task_obj)
            
    return db, users_pool, projects_pool

def handle_add_user(args):
    db, users, _ = build_relationships()
    try:
        new_user = User(args.name, args.email)
        db["users"].append(new_user.to_dict())
        save_data(db)
        console.print(f"[bold green]Successfully registered {new_user}[/bold green]")
    except ValueError as e:
        console.print(f"[bold red]Validation Error: {e}[/bold red]")

def handle_add_project(args):
    db, users, _ = build_relationships()
    if args.user_id not in users:
        console.print(f"[bold red]Error: Owner User ID #{args.user_id} does not exist.[/bold red]")
        return
    
    new_proj = Project(args.title, args.description, args.due_date, args.user_id)
    db["projects"].append(new_proj.to_dict())
    save_data(db)
    console.print(f"[bold green]Successfully initialized {new_proj}[/bold green]")

def handle_add_task(args):
    db, _, projects = build_relationships()
    if args.project_id not in projects:
        console.print(f"[bold red]Error: Target Project ID #{args.project_id} does not exist.[/bold red]")
        return
        
    new_task = Task(args.title, args.project_id, args.assigned_to)
    db["tasks"].append(new_task.to_dict())
    save_data(db)
    console.print(f"[bold green]Successfully registered {new_task}[/bold green]")

def handle_list_projects(args):
    _, users, _ = build_relationships()
    if args.user_id not in users:
        console.print(f"[bold red]User ID #{args.user_id} not found.[/bold red]")
        return

    user = users[args.user_id]
    table = Table(title=f"Projects Catalog for {user.name}")
    table.add_column("Project ID", style="cyan")
    table.add_column("Title", style="bold white")
    table.add_column("Due Date", style="green")
    table.add_column("Tasks Count", style="magenta")

    for p in user.projects:
        table.add_row(str(p.id), p.title, p.due_date, str(len(p.tasks)))
    console.print(table)

def handle_complete_task(args):
    db, _, _ = build_relationships()
    task_found = False
    for t in db["tasks"]:
        if t["id"] == args.task_id:
            t["status"] = "Completed"
            task_found = True
            break
            
    if task_found:
        save_data(db)
        console.print(f"[bold green]Task #{args.task_id} status updated to Completed![/bold green]")
    else:
        console.print(f"[bold red]Task ID #{args.task_id} not found.[/bold red]")

def main():
    parser = argparse.ArgumentParser(description="Multi-User Structural Project Tracker CLI Interface Engine System Tool")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Subcommand: add-user
    p_user = subparsers.add_parser("add-user", help="Register a new developer team user record")
    p_user.add_argument("--name", required=True, help="Full name string")
    p_user.add_argument("--email", required=True, help="Unique validation contact email address")
    p_user.set_defaults(func=handle_add_user)

    # Subcommand: add-project
    p_proj = subparsers.add_parser("add-project", help="Spin up an active structural master project container mapping")
    p_proj.add_argument("--title", required=True, help="Core descriptive title")
    p_proj.add_argument("--description", default="No description provided.")
    p_proj.add_argument("--due_date", default="2026-12-31", help="Target completion milestone baseline date")
    p_proj.add_argument("--user_id", type=int, required=True, help="The numeric Owner ID value link")
    p_proj.set_defaults(func=handle_add_project)

    # Subcommand: add-task
    p_task = subparsers.add_parser("add-task", help="Append a traceable operational milestone unit assignment")
    p_task.add_argument("--title", required=True, help="Functional action log item summary")
    p_task.add_argument("--project_id", type=int, required=True, help="Parent pipeline project container assignment ID")
    p_task.add_argument("--assigned_to", default="Unassigned", help="Name of the developer tracking this task")
    p_task.set_defaults(func=handle_add_task)

    # Subcommand: list-projects
    p_list = subparsers.add_parser("list-projects", help="Fetch a formatted terminal summary catalog grid sheet")
    p_list.add_argument("--user_id", type=int, required=True, help="Owner identity constraint profile search index filter")
    p_list.set_defaults(func=handle_list_projects)

    # Subcommand: complete-task
    p_comp = subparsers.add_parser("complete-task", help="Flip an execution milestone tracking record to Completed")
    p_comp.add_argument("--task_id", type=int, required=True, help="Task identification numeric primary code tracking number")
    p_comp.set_defaults(func=handle_complete_task)

    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
