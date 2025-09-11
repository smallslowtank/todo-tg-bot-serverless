import logging
from datetime import datetime

from config import settings
from core.entities import CreateTask
from database.repositories.task import task_repository_factory
from database.uow import unit_of_work

logger = logging.getLogger(__name__)


class TaskService:

    def __init__(self, repository_factory):
        self.task_repository_factory = repository_factory

    async def create(self, task_title: str) -> bool:
        """
        создать задачу
        """
        async with unit_of_work() as uow:
            task_repository = self.task_repository_factory(uow.session)
            existing_task = await task_repository.get_by_title(task_title)
            if existing_task:
                logger.info("%s task exist", settings.BOT_LOG_NAME)
                return False
            else:
                task = CreateTask(
                    task_id=int(datetime.now().strftime("%Y%m%d%H%M%S")),
                    task_title=task_title,
                )
                await task_repository.add(task)
                logger.info("%s add new task", settings.BOT_LOG_NAME)
                return True

    async def get_all(self) -> list[str]:
        """
        получить все задачи
        """
        async with unit_of_work() as uow:
            task_repository = self.task_repository_factory(uow.session)
            list_of_tasks = await task_repository.get_all()
            if len(list_of_tasks) != 0:
                tasks = []
                for i in list_of_tasks:
                    tasks.append(i)
                logger.info("%s get task list", settings.BOT_LOG_NAME)
                return tasks
            else:
                logger.info("%s task list empty", settings.BOT_LOG_NAME)
                return ["Список пуст"]

    async def complete(self, task_for_compliting: int) -> bool:
        """
        изменить статус задачи
        на входе получает номер задачи в списке невыполненных задач
        на выходе True, если получилось изменить статус задачи, наче - False
        """
        # получить task_id задачи и изменить статус задачи на выполнено

        async with unit_of_work() as uow:
            task_repository = self.task_repository_factory(uow.session)
            list_of_tasks = await task_repository.get_all()
            if not (0 < task_for_compliting <= len(list_of_tasks)):
                logger.info("%s number of task wrong", settings.BOT_LOG_NAME)
                return False
            task_id = list_of_tasks[task_for_compliting - 1][0]
            logger.info("%s attempt to delete task", settings.BOT_LOG_NAME)
            return await task_repository.complete(task_id=task_id)


task_service = TaskService(task_repository_factory)
