# Use Python 3.11 for stability (avoiding 3.13 compatibility issues)
FROM python:3.11-slim

# Install System Dependencies
# ffmpeg: Vital for video processing
# gcc: Required for building some python packages (if wheels missing)
RUN apt-get update && apt-get install -y \
    ffmpeg \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Set Working Directory
WORKDIR /app

# Install Python Dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy Project Files
COPY . .

# Create Directories for File Storage
RUN mkdir -p temp output assets/fonts assets/music

# Expose Port
EXPOSE 5000

# Start Application using Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "--timeout", "120", "app:app"]
