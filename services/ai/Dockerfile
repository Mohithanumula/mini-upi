# 1. Start from a small Linux image that already has Python installed
FROM python:3.14-slim

# 2. Python settings that suit containers
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. Create a folder inside the container and work from there
WORKDIR /app

# 4. Copy the shopping list first, then install everything on it
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Now copy your actual code
COPY app ./app

# 6. Security: create a normal user, and don't run as root
RUN useradd --create-home appuser
USER appuser

# 7. Document which port the app listens on
EXPOSE 8000

# 8. The command that runs when the container starts
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
