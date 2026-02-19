import random
import string
import datetime
import uuid
from fastapi import APIRouter, HTTPException, Depends, Request, UploadFile, File, Form
from passlib.hash import bcrypt
from pydantic import BaseModel
from jose import JWTError, jwt
from pymongo import MongoClient
import gridfs
from gridfs.errors import NoFile
from fastapi.responses import StreamingResponse

from utils.email import send_verification_email
from database.userDB import users

# ——— CONFIG ———
SECRET_KEY = "your-secret-key"  # 🔒 Use environment variables in production
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# MongoDB + GridFS
client = MongoClient("mongodb://localhost:27017")
db = client["your_database_name"]
fs = gridfs.GridFS(db)

# In-memory verification store
pending_verifications: dict[str, dict] = {}

router = APIRouter()

# ——— Pydantic Schemas ———
class VerifySchema(BaseModel):
    email: str
    code: str

class UserSignIn(BaseModel):
    email: str
    password: str

# ——— Helpers ———
def generate_code(length: int = 6) -> str:
    return "".join(random.choices(string.digits, k=length))

def create_access_token(data: dict, expires_delta: datetime.timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.datetime.utcnow() + (expires_delta or datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(request: Request):
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    token = auth_header.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if not email:
            raise HTTPException(status_code=401, detail="Invalid token payload")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token decode failed")
    user = users.find_one({"email": email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "_id": str(user["_id"]),
        "name": user["name"],
        "email": user["email"],
        "is_verified": user["is_verified"],
        "photoURL": user.get("photoURL")
    }

def store_image_in_mongo(photo: UploadFile):
    ext = photo.filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    content = photo.file.read()
    file_id = fs.put(content, filename=filename, content_type=photo.content_type)
    return str(file_id)

# ——— Routes ———

@router.post("/send-code")
async def send_code(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    photo: UploadFile | None = File(None),
):
    if users.find_one({"email": email}):
        raise HTTPException(status_code=400, detail="Email already exists")

    code = generate_code()
    pending_verifications[email] = {
        "code": code,
        "password": bcrypt.hash(password),
        "name": name,
        "photo": photo,
    }

    send_verification_email(email, code)
    return {"message": "Verification code sent to email"}

@router.post("/verify-email")
def verify_email(data: VerifySchema):
    record = pending_verifications.get(data.email)
    if not record:
        raise HTTPException(status_code=404, detail="Verification not requested")
    if record["code"] != data.code:
        raise HTTPException(status_code=400, detail="Invalid verification code")

    photo_id = None
    if record["photo"]:
        photo_id = store_image_in_mongo(record["photo"])

    users.insert_one({
        "name": record["name"],
        "email": data.email,
        "password": record["password"],
        "is_verified": True,
        "created_at": datetime.datetime.utcnow(),
        "photoURL": photo_id,
    })
    del pending_verifications[data.email]
    return {"message": "Email verified and user registered"}

@router.post("/signin")
def signin(user: UserSignIn):
    db_user = users.find_one({"email": user.email})
    if not db_user or not bcrypt.verify(user.password, db_user["password"]):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    if not db_user.get("is_verified"):
        raise HTTPException(status_code=403, detail="Email not verified")
    token = create_access_token({"sub": user.email})
    return {
        "token": token,
        "user": {
            "_id": str(db_user["_id"]),
            "name": db_user["name"],
            "email": db_user["email"],
            "is_verified": db_user["is_verified"],
            "photoURL": db_user.get("photoURL"),
        },
    }

@router.get("/me")
def get_profile(current_user: dict = Depends(get_current_user)):
    photo_url = None
    if current_user.get("photoURL"):
        try:
            stored = fs.get(current_user["photoURL"])
            photo_url = f"/api/auth/photo/{current_user['photoURL']}"  # Recommended: serve file
        except NoFile:
            photo_url = None
    return {**current_user, "photoURL": photo_url}

@router.get("/photo/{file_id}")
def get_photo(file_id: str):
    try:
        file = fs.get(file_id)
        return StreamingResponse(file, media_type=file.content_type)
    except NoFile:
        raise HTTPException(status_code=404, detail="Photo not found")

@router.put("/update-name")
async def update_name(
    name: str = Form(...),
    photo: UploadFile | None = File(None),
    current_user: dict = Depends(get_current_user),
):
    photo_id = current_user.get("photoURL")
    if photo:
        photo_id = store_image_in_mongo(photo)
    users.update_one(
        {"email": current_user["email"]},
        {"$set": {"name": name, "photoURL": photo_id}}
    )
    updated = users.find_one({"email": current_user["email"]})
    return {
        "_id": str(updated["_id"]),
        "name": updated["name"],
        "email": updated["email"],
        "is_verified": updated["is_verified"],
        "photoURL": updated.get("photoURL"),
    }

@router.put("/update-photo")
async def update_photo(
    photo: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    new_id = store_image_in_mongo(photo)
    users.update_one(
        {"email": current_user["email"]},
        {"$set": {"photoURL": new_id}}
    )
    updated = users.find_one({"email": current_user["email"]})
    return {
        "_id": str(updated["_id"]),
        "name": updated["name"],
        "email": updated["email"],
        "is_verified": updated["is_verified"],
        "photoURL": updated.get("photoURL"),
    }
