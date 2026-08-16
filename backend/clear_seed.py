from database import SessionLocal
import models

db = SessionLocal()
try:
    project = db.query(models.Project).filter(models.Project.name == "Benchmark Project").first()
    if project:
        deleted = db.query(models.Task).filter(models.Task.project_id == project.id).delete()
        db.query(models.Project).filter(models.Project.id == project.id).delete()
        db.commit()
        print(f"Deleted {deleted} seed tasks and the Benchmark Project.")
    else:
        print("No Benchmark Project found.")
finally:
    db.close()