from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---- Department ----
class DepartmentBase(BaseModel):
    name: str


class DepartmentCreate(DepartmentBase):
    pass


class DepartmentRead(DepartmentBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---- Employee ----
class EmployeeBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    job_title: str
    hire_date: date
    department_id: int | None = None
    manager_id: int | None = None


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: EmailStr | None = None
    job_title: str | None = None
    hire_date: date | None = None
    department_id: int | None = None
    manager_id: int | None = None


class EmployeeRead(EmployeeBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    department: DepartmentRead | None = None


# ---- Performance Review ----
class PerformanceReviewBase(BaseModel):
    review_period: str
    rating: int = Field(ge=1, le=5)
    summary: str | None = None
    reviewer: str | None = None
    reviewed_on: date


class PerformanceReviewCreate(PerformanceReviewBase):
    pass


class PerformanceReviewRead(PerformanceReviewBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    employee_id: int


# ---- Competency ----
class CompetencyBase(BaseModel):
    name: str
    category: str | None = None


class CompetencyCreate(CompetencyBase):
    pass


class CompetencyRead(CompetencyBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---- Skill gap report ----
class SkillGapRow(BaseModel):
    employee_id: int
    employee_name: str
    competency: str
    current_level: int
    required_level: int
    gap: int
