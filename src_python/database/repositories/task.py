from sqlalchemy import insert, select, update
from sqlalchemy.orm import Session

from core.entities import CreateTask
from database.models.task import Task


class TaskRepository:

    def __init__(self, session: Session):
        self.session = session

    async def get_by_title(self, task_title: str) -> CreateTask | None:
        try:
            stmt = select(Task).filter(
                Task.task_title == task_title,
                Task.task_completed.is_(False),
            )
            result = await self.session.execute(stmt)  # type: ignore
            return result.scalars().first()
        except:
            return None

    async def get_all(self) -> list[tuple[int, str]]:
        try:
            stmt = (
                select(Task.task_id, Task.task_title)
                .where(Task.task_completed == False)
                .order_by(Task.task_id.asc())
            )
            result = await self.session.execute(stmt)  # type: ignore
            return result.all()
        except:
            return []

    async def complete(self, task_id: int) -> bool:
        stmt = (
            update(Task)
            .where(Task.task_id == task_id)
            .values(task_completed=True)
            .execution_options(synchronize_session="fetch")
        )
        try:
            await self.session.execute(stmt)  # type: ignore
            return True
        except:
            return False

    async def add(self, task: CreateTask) -> bool:
        try:
            stmt = insert(Task).values(
                task_id=task.task_id,
                task_title=task.task_title,
                task_completed=False,
            )
            await self.session.execute(stmt)  # type: ignore
            return True
        except:
            return False


def task_repository_factory(session):
    return TaskRepository(session)
