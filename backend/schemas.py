from pydantic import BaseModel, field_validator
from typing import Optional
from models import PriorityEnum


class TaskBase(BaseModel):
    title: str
    priority: PriorityEnum = PriorityEnum.medium
    due_date: Optional[str] = None
    project_id: int

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, v):
        if not v.strip():
            raise ValueError("title cannot be blank")
        return v


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    priority: Optional[PriorityEnum] = None
    due_date: Optional[str] = None


class TaskOut(TaskBase):
    id: int

    class Config:
        from_attributes = True


class ProjectBase(BaseModel):
    name: str
    owner_id: int


class ProjectCreate(ProjectBase):
    pass


class ProjectOut(ProjectBase):
    id: int

    class Config:
        from_attributes = True


class UserBase(BaseModel):
    name: str
    email: str


class UserCreate(UserBase):
    pass


class UserOut(UserBase):
    id: int

    class Config:
        from_attributes = True
        
class QuickAddRequest(BaseModel):
    description: str
    project_id: int