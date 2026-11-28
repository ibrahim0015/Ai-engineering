
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from rag import RAGAssistant


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Initialize RAG once when server starts
    app.state.rag = RAGAssistant()

    yield

    # Cleanup can go here if needed


app = FastAPI(
    title="RAG Assistant",
    lifespan=lifespan
)

templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "response": None,
            "error": None
        }
    )


@app.post("/", response_class=HTMLResponse)
async def ask_question(
    request: Request,
    query: str = Form(...)
):

    try:

        if not query.strip():
            raise HTTPException(
                status_code=400,
                detail="Query cannot be empty."
            )

        # Use already initialized RAG system
        result = request.app.state.rag.ask(query)

        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "response": result,
                "error": None,
                "query": query
            }
        )

    except HTTPException as e:

        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "response": None,
                "error": e.detail
            }
        )

    except Exception as e:

        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "response": None,
                "error": f"Unexpected error: {str(e)}"
            }
        )
