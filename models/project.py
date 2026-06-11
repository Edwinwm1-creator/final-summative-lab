class Project:
    _id_counter = 1

    def __init__(self, title, description, due_date, user_id, project_id=None):
        self.title = title
        self.description = description
        self.due_date = due_date
        self.user_id = user_id  # Foreign Key linking to User
        
        if project_id:
            self.id = project_id
            if project_id >= Project._id_counter:
                Project._id_counter = project_id + 1
        else:
            self.id = Project._id_counter
            Project._id_counter += 1
            
        self.tasks = []  # One-to-Many Relationship container

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "user_id": self.user_id
        }

    def __str__(self):
        return f"[Project #{self.id}] '{self.title}' (Owner: User #{self.user_id})"
