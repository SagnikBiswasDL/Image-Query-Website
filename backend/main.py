from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from auth import hash_password, verify_password, create_access_token

from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from auth import SECRET_KEY, ALGORITHM

# The Signpost:
# Tells FastAPI that users will send a "Bearer" token.
# If they don't have one, the docs will point them to the "/token" url.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app = FastAPI()

async def get_current_user(token: str = Depends(oauth2_scheme)):
    # 1. Decode the token (Read the ID badge)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    # 2. Check the Guest List (DB)
    # Note: We just look up the key in the dictionary
    user = users_db.get(username)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
        
    return user

# --- CORS Setup (Keeps frontend working) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Temporary Database ---
users_db = {}

# --- Pydantic Models ---
class UserCreate(BaseModel):
    username: str
    password: str

# --- Endpoints ---
@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/register")
def register(user: UserCreate):
    if user.username in users_db:
        raise HTTPException(status_code=400, detail="User already exists")
    
    # Hash password before saving
    hashed_pw = hash_password(user.password)
    users_db[user.username] = {"username": user.username, "password": hashed_pw}
    
    return {"message": "User created successfully"}

@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # 1. Check if user exists
    user_dict = users_db.get(form_data.username)
    if not user_dict:
        raise HTTPException(status_code=400, detail="Incorrect username or password")

    # 2. Check if password matches
    if not verify_password(form_data.password, user_dict["password"]):
        raise HTTPException(status_code=400, detail="Incorrect username or password")

    # 3. Create the token
    # "sub" (subject) is a standard key for "who is this token for?"
    access_token = create_access_token(data={"sub": user_dict["username"]})

    # 4. Return the token
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me")
async def read_users_me(current_user: dict = Depends(get_current_user)):
    return current_user