from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path

from warriorpy.web.game_session import GameSession, DEFAULT_AI

app = FastAPI()

BASE = Path(__file__).parent
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "templates")

session = GameSession()


def _ctx(request: Request, ai_code: str = None) -> dict:
    return {
        "state": session._state(),
        "ai_code": ai_code if ai_code is not None else session.ai_code,
        "level_count": 9,
    }


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(request, "index.html", _ctx(request))


@app.post("/reset", response_class=HTMLResponse)
async def reset(request: Request, level: int = Form(1), ai_code: str = Form(DEFAULT_AI)):
    session.reset(level_num=level, ai_code=ai_code)
    return templates.TemplateResponse(request, "partials/game.html", _ctx(request, ai_code))


@app.post("/step", response_class=HTMLResponse)
async def step(request: Request):
    session.step()
    return templates.TemplateResponse(request, "partials/game.html", _ctx(request))


@app.post("/run", response_class=HTMLResponse)
async def run(request: Request):
    for _ in range(100):
        if session.done:
            break
        session.step()
    return templates.TemplateResponse(request, "partials/game.html", _ctx(request))


@app.post("/next-level", response_class=HTMLResponse)
async def next_level(request: Request, ai_code: str = Form(DEFAULT_AI)):
    next_num = min(session.level_num + 1, 9)
    session.reset(level_num=next_num, ai_code=ai_code)
    return templates.TemplateResponse(request, "partials/game.html", _ctx(request, ai_code))
