"""Hugging Face Gradio Space entry point that mounts the AttritionIQ FastAPI app."""

import gradio as gr
from app.main import app as fastapi_app

with gr.Blocks(title="AttritionIQ API") as demo:
    gr.Markdown(
        "# AttritionIQ API\n"
        "FastAPI + TensorFlow/Keras backend is running.\n\n"
        "- Health check: `/api/health`\n"
        "- Swagger docs: `/docs`"
    )

# Mount Gradio at '/' while keeping all FastAPI routes at '/api/*' and '/docs'
app = gr.mount_gradio_app(fastapi_app, demo, path="/")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=7860)
