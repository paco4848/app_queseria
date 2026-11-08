from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from SCR.Db.Session import get_db
from SCR.Models.users import User
from SCR.Core.security import verify_password, create_access_token  # <-- Importa la función actualizada
# ... (importaciones de tokens JWT) ...

router = APIRouter(tags=["Authentication"])

@router.post("/token")
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # 1. Buscar al usuario en la base de datos por su username (ej: "admin" o "María Gómez")
    user = db.query(User).filter(User.username == form_data.username).first()
    
    # 2. Si el usuario no existe O la contraseña (o clave maestra) no es válida -> Error 401
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. Si pasa la validación, se genera y devuelve el token JWT
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}