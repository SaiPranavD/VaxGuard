import secrets
import time
from typing import Literal

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field

from .storage import audit

router = APIRouter(prefix="/api/v1")
hasher = PasswordHasher()


def sql(c, query, *args):
    return c.exec_driver_sql(query, args)


def rows(c, query, *args):
    return [dict(r) for r in sql(c, query, *args).mappings()]


def require(condition, code=403, message="Access denied"):
    if not condition:
        raise HTTPException(code, message)


def transaction(request: Request):
    with request.app.state.engine.begin() as c:
        if request.method != "GET":
            require(request.headers.get("x-vaxguard") == "1")
            require(
                request.headers.get("origin", str(request.base_url).rstrip("/"))
                == str(request.base_url).rstrip("/")
            )
            sql(c, "BEGIN IMMEDIATE")
        yield c


DB = Depends(transaction, scope="function")


def identity(c, state, token):
    try:
        claims = jwt.decode(token or "", state.key, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Sign in required")
    found = rows(
        c,
        """SELECT u.login,role,site,s.id FROM sessions s JOIN users u USING(login)
                     WHERE s.id=? AND active=1 AND expires>?""",
        claims["jti"],
        time.time(),
    )
    require(found, 401, "Session ended")
    return found[0]


def user(request: Request, c=DB):
    return identity(c, request.app.state, request.cookies.get(request.app.state.cookie))


U = Depends(user)


def permit(u, roles, site=None):
    require(u["role"] in roles.split())
    if site is not None and u["role"] != "SA":
        require(site == u["site"], 404, "Unavailable")


class Credentials(BaseModel):
    login: str = Field(pattern=r"^[a-zA-Z0-9_.-]{1,48}$")
    password: str = Field(min_length=1, max_length=128)


class Grant(BaseModel):
    role: Literal["SA", "FM", "CO", "TO", "MT", "QC"]
    site: str = Field(min_length=1, max_length=64)
    active: bool = True


class Account(Credentials, Grant):
    password: str = Field(min_length=12, max_length=128)


def profile(u):
    return {k: u[k] for k in ("login", "role", "site")}


@router.post("/sessions")
def login(body: Credentials, request: Request, response: Response, c=DB):
    now = int(time.time())
    ip = request.client.host
    sql(c, "DELETE FROM failures WHERE at<?", now - 60)
    require(
        sql(c, "SELECT count(*) FROM failures WHERE ip=?", ip).scalar() < 10,
        429,
        "Retry later",
    )
    found = rows(c, "SELECT * FROM users WHERE login=? AND active=1", body.login)
    try:
        valid = hasher.verify(
            found[0]["hash"] if found else request.app.state.dummy, body.password
        )
    except VerificationError:
        valid = False
    if not valid or not found:
        sql(c, "INSERT INTO failures VALUES(?,?)", ip, now)
        audit(c, body.login, "login", "sessions", outcome="failure")
        response.status_code = 401
        return {"detail": "Invalid credentials"}
    sid = secrets.token_urlsafe()
    exp = now + 3600
    sql(c, "DELETE FROM sessions WHERE expires<=?", now)
    sql(c, "INSERT INTO sessions VALUES(?,?,?)", sid, body.login, exp)
    token = jwt.encode(
        {"exp": exp, "jti": sid}, request.app.state.key, algorithm="HS256"
    )
    response.set_cookie(
        request.app.state.cookie, token, httponly=True, samesite="strict", max_age=3600
    )
    audit(c, body.login, "login", "sessions")
    return profile(found[0])


@router.get("/sessions/current")
def current(u=U):
    return profile(u)


@router.delete("/sessions/current")
def logout(request: Request, response: Response, c=DB, u=U):
    sql(c, "DELETE FROM sessions WHERE id=?", u["id"])
    response.delete_cookie(request.app.state.cookie)
    audit(c, u["login"], "logout", "sessions")
    return {"ok": True}


@router.get("/users")
def users(c=DB, u=U):
    permit(u, "SA")
    return rows(c, "SELECT login,role,site,active FROM users")


@router.post("/users", status_code=201)
def add(body: Account, c=DB, u=U):
    permit(u, "SA")
    sql(
        c,
        "INSERT INTO users VALUES(?,?,?,?,?)",
        body.login,
        hasher.hash(body.password),
        body.role,
        body.site,
        body.active,
    )
    audit(c, u["login"], "create", body.login, changes={"role": body.role})
    return profile(body.model_dump())


@router.patch("/users/{name}")
def grant(name: str, body: Grant, c=DB, u=U):
    permit(u, "SA")
    require(name != u["login"], 409, "Cannot edit own grant")
    require(
        sql(
            c,
            "UPDATE users SET role=?,site=?,active=? WHERE login=?",
            body.role,
            body.site,
            body.active,
            name,
        ).rowcount,
        404,
    )
    sql(c, "DELETE FROM sessions WHERE login=?", name)
    audit(
        c, u["login"], "grant", name, changes={"role": body.role, "status": body.active}
    )
    return body
