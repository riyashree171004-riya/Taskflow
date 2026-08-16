import random
from database import SessionLocal, engine
import models

models.Base.metadata.create_all(bind=engine)

PRIORITIES = ["low", "medium", "high"]


def seed_data():
    db = SessionLocal()
    try:
        # Ek user aur project banao (agar pehle se exist nahi karte)
        user = db.query(models.User).filter(models.User.email == "seed@example.com").first()
        if not user:
            user = models.User(name="Seed User", email="seed@example.com")
            db.add(user)
            db.commit()
            db.refresh(user)

        project = db.query(models.Project).filter(models.Project.name == "Benchmark Project").first()
        if not project:
            project = models.Project(name="Benchmark Project", owner_id=user.id)
            db.add(project)
            db.commit()
            db.refresh(project)

        # 3000 naye tasks add karo is project mein
        count_before = db.query(models.Task).filter(models.Task.project_id == project.id).count()
        to_add = 3000 - count_before

        if to_add > 0:
            for i in range(to_add):
                task = models.Task(
                    title=f"Seed Task {count_before + i + 1}",
                    priority=random.choice(PRIORITIES),
                    due_date=None,
                    project_id=project.id,
                )
                db.add(task)
            db.commit()
            print(f"Added {to_add} tasks. Total now: {count_before + to_add}")
        else:
            print(f"Already have {count_before} tasks in project {project.id}, no new tasks added.")

    finally:
        db.close()


if __name__ == "__main__":
    seed_data()