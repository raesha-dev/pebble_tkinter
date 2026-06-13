"""Thin controller facade used by views and future API integrations."""
from services import auth_service, child_service, vaccine_service


class PebbleController:
    def login(self, username, password):
        return auth_service.login(username, password)

    def register_user(self, username, password, role, name=None, contact=None, locality_id=None):
        return auth_service.register(username, password, role, name=name, contact=contact, locality_id=locality_id)

    def children(self, search=None):
        return child_service.list_children(search)

    def save_child(self, **payload):
        return child_service.add_child(
            payload["name"],
            payload["dob"],
            payload.get("gender"),
            payload.get("blood_group"),
            payload.get("category"),
            payload.get("guardian_id"),
            payload.get("locality_id"),
        )

    def schedule(self, child):
        return vaccine_service.schedule_for_child(child)
