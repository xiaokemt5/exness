from fastapi import FastAPI, HTTPException, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from datetime import datetime
import secrets
import database as db

app = FastAPI(title="Grid Bot License Server")
templates = Jinja2Templates(directory="templates")

# 简单 session：存内存（重启失效，生产可换 Redis）
_sessions: dict[str, str] = {}

db.init_db()


# ─── License 验证 API（机器人调用）────────────────────────────────────────────

class VerifyRequest(BaseModel):
    license_key: str


class VerifyResponse(BaseModel):
    valid: bool
    message: str
    expires_at: str | None = None


@app.post("/api/verify", response_model=VerifyResponse)
def verify(req: VerifyRequest):
    user = db.get_user_by_key(req.license_key)
    if not user:
        return VerifyResponse(valid=False, message="License Key 不存在")
    if not user.is_active:
        return VerifyResponse(valid=False, message="授权已被禁用")
    if datetime.utcnow() > user.expires_at:
        return VerifyResponse(valid=False, message="授权已到期，请续费")
    return VerifyResponse(valid=True, message="验证通过", expires_at=user.expires_at.isoformat())


# ─── 管理员登录 ───────────────────────────────────────────────────────────────

def get_admin(request: Request):
    token = request.cookies.get("admin_token")
    if not token or token not in _sessions:
        raise HTTPException(status_code=302, headers={"Location": "/admin/login"})
    return _sessions[token]


@app.get("/admin/login", response_class=HTMLResponse)
def login_page(request: Request, error: str = ""):
    return templates.TemplateResponse("admin.html", {
        "request": request, "page": "login", "error": error
    })


@app.post("/admin/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    if not db.verify_admin(username, password):
        return templates.TemplateResponse("admin.html", {
            "request": request, "page": "login", "error": "用户名或密码错误"
        })
    token = secrets.token_hex(32)
    _sessions[token] = username
    response = RedirectResponse("/admin/users", status_code=302)
    response.set_cookie("admin_token", token, httponly=True)
    return response


@app.get("/admin/logout")
def logout(request: Request):
    token = request.cookies.get("admin_token")
    _sessions.pop(token, None)
    return RedirectResponse("/admin/login", status_code=302)


# ─── 用户管理页 ───────────────────────────────────────────────────────────────

@app.get("/admin/users", response_class=HTMLResponse)
def users_page(request: Request, admin=Depends(get_admin)):
    users = db.list_users()
    now = datetime.utcnow()
    return templates.TemplateResponse("admin.html", {
        "request": request, "page": "users", "users": users, "now": now
    })


@app.post("/admin/users/create")
def create_user(
    name: str = Form(...),
    email: str = Form(...),
    months: int = Form(1),
    admin=Depends(get_admin),
):
    try:
        db.create_user(name, email, months)
    except Exception as e:
        raise HTTPException(400, detail=str(e))
    return RedirectResponse("/admin/users", status_code=302)


@app.post("/admin/users/{user_id}/extend")
def extend_user(user_id: int, months: int = Form(1), admin=Depends(get_admin)):
    db.extend_user(user_id, months)
    return RedirectResponse("/admin/users", status_code=302)


@app.post("/admin/users/{user_id}/disable")
def disable_user(user_id: int, admin=Depends(get_admin)):
    db.set_active(user_id, False)
    return RedirectResponse("/admin/users", status_code=302)


@app.post("/admin/users/{user_id}/enable")
def enable_user(user_id: int, admin=Depends(get_admin)):
    db.set_active(user_id, True)
    return RedirectResponse("/admin/users", status_code=302)


@app.post("/admin/users/{user_id}/delete")
def delete_user(user_id: int, admin=Depends(get_admin)):
    db.delete_user(user_id)
    return RedirectResponse("/admin/users", status_code=302)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
