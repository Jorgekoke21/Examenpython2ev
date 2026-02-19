from datetime import timedelta
from typing import List

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

import models
import schemas
from auth import authenticate_user, create_access_token, get_current_user
from database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="API de Incidencias")


@app.get("/incidencias", response_model=List[schemas.Incidencia])
def obtener_incidencias(db: Session = Depends(get_db)):
    return db.query(models.Incidencia).all()


@app.post("/incidencias", response_model=schemas.Incidencia, status_code=status.HTTP_201_CREATED)
def crear_incidencia(
    incidencia: schemas.IncidenciaCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    nueva_incidencia = models.Incidencia(
        titulo=incidencia.titulo,
        descripcion=incidencia.descripcion,
        prioridad=incidencia.prioridad,
        estado=incidencia.estado,
    )
    db.add(nueva_incidencia)
    db.commit()
    db.refresh(nueva_incidencia)
    return nueva_incidencia


@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user["username"]},
        expires_delta=access_token_expires,
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/me")
def read_me(current_user=Depends(get_current_user)):
    return {"usuario": current_user["username"]}
