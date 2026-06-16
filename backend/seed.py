"""Populate the database with sample ACME Inc. data for local development.

Run with:  python seed.py
This is idempotent-ish: it skips seeding if employees already exist.
"""

from datetime import date

from app.database import Base, SessionLocal, engine
from app import models


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(models.Employee).count() > 0:
            print("Database already seeded; skipping.")
            return

        eng = models.Department(name="Engineering")
        sales = models.Department(name="Sales")
        hr = models.Department(name="People & Culture")
        db.add_all([eng, sales, hr])
        db.flush()

        comm = models.Competency(name="Communication", category="Core")
        lead = models.Competency(name="Leadership", category="Core")
        py = models.Competency(name="Python", category="Technical")
        cloud = models.Competency(name="Cloud / AWS", category="Technical")
        db.add_all([comm, lead, py, cloud])
        db.flush()

        alice = models.Employee(
            first_name="Alice", last_name="Nguyen", email="alice.nguyen@acmecorp.com",
            job_title="Engineering Manager", hire_date=date(2019, 3, 11), department=eng,
        )
        db.add(alice)
        db.flush()

        bob = models.Employee(
            first_name="Bob", last_name="Carter", email="bob.carter@acmecorp.com",
            job_title="Senior Software Engineer", hire_date=date(2021, 7, 1),
            department=eng, manager=alice,
        )
        carol = models.Employee(
            first_name="Carol", last_name="Diaz", email="carol.diaz@acmecorp.com",
            job_title="Software Engineer", hire_date=date(2023, 1, 16),
            department=eng, manager=alice,
        )
        dan = models.Employee(
            first_name="Dan", last_name="Okafor", email="dan.okafor@acmecorp.com",
            job_title="Account Executive", hire_date=date(2022, 9, 5), department=sales,
        )
        db.add_all([bob, carol, dan])
        db.flush()

        db.add_all([
            models.PerformanceReview(employee=bob, review_period="2025-H1", rating=5,
                summary="Exceeds expectations; led the billing migration.",
                reviewer="Alice Nguyen", reviewed_on=date(2025, 6, 30)),
            models.PerformanceReview(employee=bob, review_period="2024-H2", rating=4,
                summary="Strong delivery, growing into a lead role.",
                reviewer="Alice Nguyen", reviewed_on=date(2024, 12, 20)),
            models.PerformanceReview(employee=carol, review_period="2025-H1", rating=3,
                summary="Solid contributor; needs depth in cloud infra.",
                reviewer="Alice Nguyen", reviewed_on=date(2025, 6, 30)),
            models.PerformanceReview(employee=dan, review_period="2025-H1", rating=4,
                summary="Beat quota by 12%.", reviewer="Sales Director",
                reviewed_on=date(2025, 6, 28)),
        ])

        db.add_all([
            models.EmployeeCompetency(employee=bob, competency=py, current_level=5, required_level=4),
            models.EmployeeCompetency(employee=bob, competency=cloud, current_level=3, required_level=4),
            models.EmployeeCompetency(employee=carol, competency=py, current_level=3, required_level=4),
            models.EmployeeCompetency(employee=carol, competency=cloud, current_level=2, required_level=4),
            models.EmployeeCompetency(employee=dan, competency=comm, current_level=4, required_level=4),
        ])

        db.add_all([
            models.TrainingRecord(employee=carol, title="AWS Cloud Practitioner",
                provider="AWS Training", status="in_progress"),
            models.TrainingRecord(employee=bob, title="Tech Lead Fundamentals",
                provider="Internal Academy", status="completed", completed_on=date(2025, 2, 14)),
        ])

        db.commit()
        print("Seeded sample ACME data: 3 departments, 4 employees, reviews, competencies, training.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
