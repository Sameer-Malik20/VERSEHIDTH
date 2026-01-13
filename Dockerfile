FROM python:3.10

WORKDIR /app

# -----------------------------
# Install Python Dependencies
# -----------------------------
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# -----------------------------
# Copy Backend Code + Data
# -----------------------------
COPY main.py .
COPY utils.py .
COPY data ./data

# -----------------------------
# Build React App
# -----------------------------
RUN apt update && apt install -y nodejs npm
RUN cd frontend && npm install && npm run build

# -----------------------------
# Expose Port
# -----------------------------
EXPOSE 8000

# -----------------------------
# Run FastAPI Server
# -----------------------------
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
