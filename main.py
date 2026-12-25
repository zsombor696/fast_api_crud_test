from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pathlib import Path
import json

app = FastAPI()

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

class Item(BaseModel):
    name: str
    price: float
    is_offer: bool | None = None

@app.post("/files/{filename}")
def create_file(filename: str, item: Item):
    file_path = DATA_DIR / f"{filename}.json"
    if file_path.exists():
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            data = [data]
    else:
        data = []

    data.append(item.model_dump())
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    return {"message": f"Hozzáadva: {filename}.json", "data": item}

@app.put("/files/{filename}")
def save_file(filename: str, item: Item):
    file_path = DATA_DIR / f"{filename}.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(item.model_dump(), f, indent=4, ensure_ascii=False)
    return {"message": f"{filename}.json elmentve!", "data": item}

@app.get("/files/{filename}")
def read_file(filename: str):
    file_path = DATA_DIR / f"{filename}.json"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Nincs ilyen fájl")
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {"filename": f"{filename}.json", "data": data}

@app.delete("/files/{filename}/{item_name}")
def delete_item_from_file(filename: str, item_name: str):
    file_path = DATA_DIR / f"{filename}.json"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Nincs ilyen fájl")

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    new_data = [item for item in data if item.get("name") != item_name]

    if len(new_data) == len(data):
        raise HTTPException(status_code=404, detail="Nincs ilyen nevű elem a fájlban")

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(new_data, f, indent=4, ensure_ascii=False)

    return {"message": f"'{item_name}' törölve a(z) {filename}.json fájlból!", "remaining": len(new_data)}