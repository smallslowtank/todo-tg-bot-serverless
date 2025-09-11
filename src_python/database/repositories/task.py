import logging
from sqlalchemy import insert, select, update
from sqlalchemy.orm import Session

from core.entities import CreateTask
from database.models.task import Task
from config import settings

logger = logging.getLogger(__name__)


class TaskRepository:

    def __init__(self, session: Session):
        self.session = session

    async def get_by_title(self, task_title: str) -> CreateTask | None:
        try:
            stmt = select(Task).filter(
                Task.task_title == task_title,
                Task.task_completed == False,
            )
            result = await self.session.execute(stmt)  # type: ignore
            return result.scalars().first()
        except Exception as e:
            logger.exception("%s fail get task by title, %s", settings.BOT_LOG_NAME, e)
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
        except Exception as e:
            logger.exception("%s fail get task list, %s", settings.BOT_LOG_NAME, e)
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
        except Exception as e:
            logger.exception("%s fail completing task, %s", settings.BOT_LOG_NAME, e)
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
        except Exception as e:
            logger.exception("%s fail add new task, %s", settings.BOT_LOG_NAME, e)
            return False


def task_repository_factory(session):
    return TaskRepository(session)
