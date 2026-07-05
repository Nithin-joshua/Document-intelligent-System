# Use a lightweight Python image to minimize storage
FROM python:3.12-slim

# Set working directory inside container
WORKDIR /app

# Install minimal system dependencies required for OpenCV and PDF processing
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file first to leverage Docker cache
COPY requirements.txt .

# FORCE CPU-only PyTorch BEFORE installing requirements to prevent downloading 2.5GB CUDA binaries
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu

# Install remaining Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy all backend source code
COPY . .

# Start FastAPI server
CMD [ "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000" ]