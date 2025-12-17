from aiogram.fsm.state import State, StatesGroup

# from aiogram.fsm.context import FSMContext


class MediaStates(StatesGroup):
    waiting_for_photo = State()
    waiting_for_video = State()
    ready_for_action = State()
