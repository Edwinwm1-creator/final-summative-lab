class Task:
    _id_counter = 1

    def __init__(self, title, project_id, assigned_to=None, status="Pending", task_id=None):
        self.title = title
        self.project_id = project_id  # Foreign Key linking to Project
        self.assigned_to = assigned_to  # Maps to a user name or ID
        self._status = status

        if task_id:
            self.id = task_id
            if task_id >= Task._id_counter:
                Task._id_counter = task_id + 1
        else:
            self.id = Task._id_counter
            Task._id_counter += 1

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        valid_statuses = ["Pending", "In Progress", "Completed"]
        if value not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")
        self._status = value

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "project_id": self.project_id,
            "assigned_to": self.assigned_to,
            "status": self._status
        }

    def __str__(self):
        return f"[Task #{self.id}] '{self.title}' - Status: {self._status}"
