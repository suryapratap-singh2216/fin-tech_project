FROM python:3.12-slim

WORKDIR /app

RUN --mount=type=cache,target=/root/.cache/pip \
    python -m pip install torch --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .

RUN --mount=type=cache,target=/root/.cache/pip \
    python -m pip install -r requirements.txt

RUN python -c "import torch; assert torch.version.cuda is None; print(torch.__version__)"

COPY . .

EXPOSE 8000 8501