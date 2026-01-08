FROM python:3.11

# 1. Set environment variables for Poetry
ENV POETRY_VERSION=1.8.3 \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1 \
    PATH="/home/user/.local/bin:$PATH"

# 2. Set working directory
WORKDIR /code

# 3. Install Poetry via pip
RUN pip install --no-cache-dir "poetry==$POETRY_VERSION"

# 4. Copy dependency files first to leverage Docker cache
# We use --chown=user:user to ensure the non-root user can access these files later
COPY --chown=user:user pyproject.toml poetry.lock* /code/

# 5. Install dependencies
# --no-root is critical: it tells Poetry to install libraries ONLY and ignore your project folder
RUN poetry install --no-root --only main

# 6. Copy the rest of the app code
COPY --chown=user:user . /code

# 7. Hugging Face User Permissions
# HF requires UID 1000 to avoid permission errors

# 1. Create the user FIRST
RUN useradd -m -u 1000 user

# 2. NOW create the logs directory and set ownership
RUN mkdir -p /code/logs && chown -R user:user /code/logs

# 3. Switch to the user
USER user

# 4. Run the app
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]