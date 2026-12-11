from fastapi import APIRouter

router = APIRouter(prefix="/file", tags=["File Info"])

@router.get("/read_info")
async def read_info():
    with open('app/data/info.txt', 'r', encoding='utf-8') as f:
        content = f.read()
    return {"status": "ok", "info": content}

@router.post("/add_info")
async def add_info(record):
    with open('app/data/info.txt', 'a', encoding='utf-8') as f:
        f.write(record + "\n")
    return {"status": "ok", "service": f"Done, {record}!"}

@router.post("/add_info/{index}")
async def add_info(index, record):
    with open('app/data/info.txt', 'a', encoding='utf-8') as f:
        f.write(f"{index}. {record}\n")
    return {"status": "ok", "service": f"Done, {record}!"}
