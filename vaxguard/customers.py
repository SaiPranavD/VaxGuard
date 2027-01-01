import secrets
import time
from hashlib import sha256

from argon2.exceptions import VerificationError
from fastapi import Depends, Request, Response
from pydantic import Field

from .auth import (
    DB,
    APIRouter,
    Credentials,
    U,
    audit,
    hasher,
    permit,
    require,
    rows,
    sql,
)
from .registry import Record

router = APIRouter(prefix="/api/v1")


def digest(value):
    return sha256(value.encode()).hexdigest()


def account(c, request):
    key = request.cookies.get(request.app.state.cookie + "_customer", "")
    result = rows(
        c,
        "SELECT login,org FROM customers JOIN customer_sessions USING(login) WHERE token=? AND expires>? AND active=1",
        digest(key),
        time.time(),
    )
    return result[0] if result else None


def member(request: Request, c=DB):
    user = account(c, request)
    require(user, 401, "Customer sign-in required")
    return user


C = Depends(member)


class Membership(Credentials):
    org: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9 ._-]{0,59}$")
    password: str = Field(min_length=12, max_length=128)


class Change(Record):
    active: bool


def provision(c, body, actor):
    sql(c, "INSERT OR IGNORE INTO organizations VALUES(?)", body.org)
    sql(
        c,
        "INSERT INTO customers(login,org,hash) VALUES(?,?,?)",
        body.login,
        body.org,
        hasher.hash(body.password),
    )
    audit(c, actor, "customer.create", body.login)


@router.get("/employee/memberships")
def members(c=DB, u=U):
    permit(u, "SA")
    return rows(c, "SELECT login,org,active FROM customers ORDER BY org,login")


@router.post("/employee/memberships", status_code=201)
def create(body: Membership, c=DB, u=U):
    permit(u, "SA")
    provision(c, body, u["login"])
    return {"message": "Customer created"}


@router.patch("/employee/memberships/{name}")
def access(name: str, body: Change, c=DB, u=U):
    permit(u, "SA")
    require(
        sql(
            c, "UPDATE customers SET active=? WHERE login=?", body.active, name
        ).rowcount,
        404,
    )
    sql(c, "DELETE FROM customer_sessions WHERE login=?", name)
    audit(c, u["login"], "customer.access", name, changes={"status": body.active})
    return {"message": "Access updated"}


@router.post("/customer/sessions")
def login(body: Credentials, request: Request, response: Response, c=DB):
    if (
        request.app.state.demo
        and body.login.lower() == "customer"
        and not sql(c, "SELECT 1 FROM customers WHERE login=?", body.login).scalar()
    ):
        body.login = "clinic"
    ip = request.client.host
    now = int(time.time())
    sql(c, "DELETE FROM client_attempts WHERE at<?", now - 60)
    require(
        sql(c, "SELECT count(*) FROM client_attempts WHERE ip=?", ip).scalar() < 10,
        429,
        "Retry later",
    )
    found = rows(c, "SELECT * FROM customers WHERE login=? AND active=1", body.login)
    try:
        ok = hasher.verify(
            found[0]["hash"] if found else request.app.state.dummy, body.password
        )
    except VerificationError:
        ok = False
    if not found or not ok:
        sql(c, "INSERT INTO client_attempts VALUES(?,?)", ip, now)
        audit(c, "customer:" + body.login, "login", "customer", outcome="failure")
        response.status_code = 401
        return {"detail": "Invalid credentials"}
    key = secrets.token_urlsafe(32)
    sql(c, "DELETE FROM customer_sessions WHERE expires<=?", now)
    sql(
        c,
        "INSERT INTO customer_sessions VALUES(?,?,?)",
        digest(key),
        body.login,
        now + 3600,
    )
    response.set_cookie(
        request.app.state.cookie + "_customer",
        key,
        httponly=True,
        samesite="strict",
        max_age=3600,
    )
    audit(c, "customer:" + body.login, "login", "customer")
    return dict(login=body.login, org=found[0]["org"])


@router.get("/customer/sessions/current")
def current(u=C):
    return u


@router.delete("/customer/sessions/current")
def logout(request: Request, response: Response, c=DB, u=C):
    cookie = request.app.state.cookie + "_customer"
    sql(
        c,
        "DELETE FROM customer_sessions WHERE token=?",
        digest(request.cookies[cookie]),
    )
    response.delete_cookie(cookie)
    audit(c, "customer:" + u["login"], "logout", "customer")
    return {"message": "Signed out"}
