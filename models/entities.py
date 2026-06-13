from dataclasses import dataclass


@dataclass
class UserModel:
    user_id: int
    username: str
    password: str
    role: str
    linked_id: int | None = None


@dataclass
class GuardianModel:
    guardian_id: int
    name: str
    contact: str | None
    type: str | None


@dataclass
class ChildModel:
    child_id: int
    name: str
    dob: str
    gender: str | None
    blood_group: str | None
    category: str | None
    guardian_id: int | None
    locality_id: int | None


@dataclass
class VaccineModel:
    vaccine_id: int
    vaccine_name: str
    recommended_age: int


@dataclass
class VaccinationRecordModel:
    record_id: int
    child_id: int
    vaccine_id: int
    date_given: str | None
    status: str | None
    proof_image: str | None
    notes: str | None
