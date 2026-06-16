from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/skill-gaps", response_model=list[schemas.SkillGapRow])
def skill_gaps(db: Session = Depends(get_db)):
    """Employees whose current competency level is below the level their role requires."""
    stmt = (
        select(models.EmployeeCompetency, models.Employee, models.Competency)
        .join(models.Employee, models.EmployeeCompetency.employee_id == models.Employee.id)
        .join(
            models.Competency,
            models.EmployeeCompetency.competency_id == models.Competency.id,
        )
        .where(models.EmployeeCompetency.current_level < models.EmployeeCompetency.required_level)
    )
    rows = []
    for link, employee, competency in db.execute(stmt):
        rows.append(
            schemas.SkillGapRow(
                employee_id=employee.id,
                employee_name=f"{employee.first_name} {employee.last_name}",
                competency=competency.name,
                current_level=link.current_level,
                required_level=link.required_level,
                gap=link.required_level - link.current_level,
            )
        )
    return rows
