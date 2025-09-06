from aiogram import Router, types, F

from keyboards.inline import get_callback_buttons
from core.services import task_service

router = Router(name=__name__)


async def create_list_of_tasks() -> str:
    """
    Формирование списка текущих задач для сообщения.
    """
    list_tasks = await task_service.get_all()
    if not list_tasks or list_tasks == ["Список пуст"]:
        return "Список пуст"

    return "\n".join(f"{i + 1}. {task[1]}" for i, task in enumerate(list_tasks))


@router.callback_query(F.data == "msg_to_task")
async def msg_to_task(callback: types.CallbackQuery):
    """
    Добавить задачу из текста сообщения.
    """
    task_title = callback.message.text if callback.message and callback.message.text else "None"  # type: ignore

    # Ответ по умолчанию
    response_text = "📝 ToDo Bot\nНе получилось добавить задачу."
    buttons = {
        "Help page": "help",
        "Tasks 📝": "list_task",
    }

    try:
        if task_title == "None":
            response_text = "📝 ToDo Bot\nСообщение должно содержать только текст."
        elif await task_service.create(task_title):
            response_text = f"📝 ToDo Bot\nДобавлена задача:\n{task_title}"
        else:
            response_text = f"📝 ToDo Bot\nУже есть задача:\n{task_title}"
    except:
        pass

    # Отправляем обновлённое сообщение
    await callback.message.edit_text(  # type: ignore
        text=response_text,
        reply_markup=get_callback_buttons(buttons=buttons, sizes=(2,)),  # type: ignore
    )


@router.callback_query(
    F.data == "list_task",
)
async def list_task(callback: types.CallbackQuery):
    """
    посмотреть список задач
    """
    await callback.message.edit_text(  # type: ignore
        text=f"📝 ToDo Bot\nСписок задач:\n{await create_list_of_tasks()}",
        reply_markup=get_callback_buttons(
            buttons={
                "Help page": "help",
            },
            sizes=(1,),
        ),  # type: ignore
    )


@router.message(F.text.startswith("/del "))
async def delete_task(message: types.Message):
    list_of_task = await create_list_of_tasks()

    try:
        args = message.text.split(" ")  # type: ignore
        if len(args) < 2:
            raise ValueError("Номер задачи не указан")

        task_number = int(args[1])
        if await task_service.complete(task_number):
            list_of_task = await create_list_of_tasks()
            text = f"📝 ToDo Bot\nЗадача удалена.\nСписок задач:\n{list_of_task}"
        else:
            text = f"📝 ToDo Bot\nНе получилось удалить задачу.\nСписок задач:\n{list_of_task}"
    except (ValueError, IndexError):
        text = f"""📝 ToDo Bot \
\nЧтобы удалить задачу из списка, нужно отправить в чат команду, \
которая будет начинаться на /del \
и через пробел будет указан номер задачи в списке. \
\nСписок задач:\n{list_of_task}"""
    except:
        text = "📝 ToDo Bot\nПроизошла ошибка при удалении задачи."

    await message.answer(
        text=text,
        reply_markup=get_callback_buttons(
            buttons={
                "Help page": "help",
            },
            sizes=(1,),
        ),
    )
