from aiogram import Router, F
from aiogram.types import CallbackQuery

from database import get_user, get_tasks, complete_task, is_task_done
from keyboards.inline import task_kb, task_action_kb, back_kb

router = Router()


@router.callback_query(F.data == "tasks")
async def show_tasks(call: CallbackQuery):
    tasks = await get_tasks()

    if not tasks:
        await call.message.edit_text(
            "📋 <b>Task Marketplace</b>\n\n"
            "😴 No tasks available right now.\nCheck back later!",
            reply_markup=back_kb(), parse_mode="HTML"
        )
        await call.answer()
        return

    text = (
        f"📋 <b>Task Marketplace</b>\n\n"
        f"Complete tasks to earn Stars!\n"
        f"📌 {len(tasks)} tasks available\n\n"
        f"Tap a task to see details 👇"
    )
    await call.message.edit_text(text, reply_markup=task_kb(tasks), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data.startswith("task_"))
async def show_task_detail(call: CallbackQuery):
    task_id = int(call.data.split("_")[1])
    user_id = call.from_user.id

    tasks = await get_tasks()
    task = next((t for t in tasks if t["task_id"] == task_id), None)

    if not task:
        await call.answer("Task not found!", show_alert=True)
        return

    done = await is_task_done(user_id, task_id)

    status = "✅ Completed" if done else "⏳ Not Done"
    text = (
        f"📌 <b>{task['title']}</b>\n\n"
        f"📝 {task['description']}\n\n"
        f"⭐ Reward: <b>{task['reward']} Stars</b>\n"
        f"🔖 Type: {task['task_type']}\n"
        f"📊 Status: {status}"
    )

    await call.message.edit_text(
        text,
        reply_markup=task_action_kb(task_id, task["task_link"], done),
        parse_mode="HTML"
    )
    await call.answer()


@router.callback_query(F.data.startswith("done_"))
async def mark_task_done(call: CallbackQuery):
    task_id = int(call.data.split("_")[1])
    user_id = call.from_user.id

    tasks = await get_tasks()
    task = next((t for t in tasks if t["task_id"] == task_id), None)

    if not task:
        await call.answer("Task not found!", show_alert=True)
        return

    success = await complete_task(user_id, task_id, task["reward"])

    if success:
        await call.answer(f"✅ Task completed! +{task['reward']} Stars!", show_alert=True)
        user = await get_user(user_id)
        await call.message.edit_text(
            f"🎉 <b>Task Completed!</b>\n\n"
            f"📌 {task['title']}\n"
            f"⭐ Earned: <b>+{task['reward']} Stars</b>\n\n"
            f"💰 New Balance: <b>{user['balance']:,} Stars</b>",
            reply_markup=back_kb(), parse_mode="HTML"
        )
    else:
        await call.answer("⚠️ Already completed or error!", show_alert=True)


@router.callback_query(F.data == "already_done")
async def already_done(call: CallbackQuery):
    await call.answer("You already completed this task!", show_alert=True)
