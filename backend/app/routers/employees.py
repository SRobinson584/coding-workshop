from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/api/employees", tags=["employees"])


@router.get("", response_model=list[schemas.EmployeeRead])
def list_employees(
    q: str | None = Query(None, description="Search name, email, or job title"),
    department_id: int | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(models.Employee)
    if department_id is not None:
        stmt = stmt.where(models.Employee.department_id == department_id)
    if q:
        like = f"%{q.lower()}%"
        stmt = stmt.where(
            (models.Employee.first_name.ilike(like))
            | (models.Employee.last_name.ilike(like))
            | (models.Employee.email.ilike(like))
            | (models.Employee.job_title.ilike(like))
        )
    return db.scalars(stmt.order_by(models.Employee.last_name)).all()


@router.get("/{employee_id}", response_model=schemas.EmployeeRead)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    employee = db.get(models.Employee, employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.post("", response_model=schemas.EmployeeRead, status_code=201)
def create_employee(payload: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    if db.scalar(select(models.Employee).where(models.Employee.email == payload.email)):
        raise HTTPException(status_code=409, detail="Email already exists")
    employee = models.Employee(**payload.model_dump())
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee


@router.patch("/{employee_id}", response_model=schemas.EmployeeRead)
def update_employee(
    employee_id: int, payload: schemas.EmployeeUpdate, db: Session = Depends(get_db)
):
    employee = db.get(models.Employee, employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(employee, field, value)
    db.commit()
    db.refresh(employee)
    return employee


@router.delete("/{employee_id}", status_code=204)
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    employee = db.get(models.Employee, employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    db.delete(employee)
    db.commit()


@router.get("/{employee_id}/reviews", response_model=list[schemas.PerformanceReviewRead])
def list_employee_reviews(employee_id: int, db: Session = Depends(get_db)):
    if not db.get(models.Employee, employee_id):
        raise HTTPException(status_code=404, detail="Employee not found")
    stmt = (
        select(models.PerformanceReview)
        .where(models.PerformanceReview.employee_id == employee_id)
        .order_by(models.PerformanceReview.reviewed_on.desc())
    )
    return db.scalars(stmt).all()


@router.post(
    "/{employee_id}/reviews", response_model=schemas.PerformanceReviewRead, status_code=201
)
def add_employee_review(
    employee_id: int,
    payload: schemas.PerformanceReviewCreate,
    db: Session = Depends(get_db),
):
    if not db.get(models.Employee, employee_id):
        raise HTTPException(status_code=404, detail="Employee not found")
    review = models.PerformanceReview(employee_id=employee_id, **payload.model_dump())
    db.add(review)
    db.commit()
    db.refresh(review)
    return review
