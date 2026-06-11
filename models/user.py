from models.person import Person

class User(Person):
    _id_counter = 1

    def __init__(self, name, email, user_id=None):
        super().__init__(name, email)
        if user_id:
            self.id = user_id
            if user_id >= User._id_counter:
                User._id_counter = user_id + 1
        else:
            self.id = User._id_counter
            User._id_counter += 1
            
        self.projects = []  # One-to-Many Relationship container

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email
        }

    def __str__(self):
        return f"[User #{self.id}] {self.name} ({self.email})"
