from fastapi import APIRouter

router = APIRouter(prefix="/file", tags=["Работа с файлом-конспектом"])

@router.get("/read_info", summary="Прочитать файл")
async def read_info():
    with open('app/data/info.txt', 'r', encoding='utf-8') as f:
        content = f.read()
    return content

@router.post("/add_info", summary="Добавить информацию в файл")
async def add_info(record):
    with open('app/data/info.txt', 'a', encoding='utf-8') as f:
        f.write(record + "\n")
    return {"status": "ok", "service": f"Добавлена запись {record}"}
