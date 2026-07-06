FROM python:3.11-slim

LABEL maintainer="AI Community Support Navigator"
LABEL description="Multi-agent community resource navigator - Kaggle x Google AI Agents Capstone"

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first (for Docker layer caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Create reports directory
RUN mkdir -p /app/reports

# Generate dataset if not present
RUN python scripts/generate_data.py

# Expose ports
EXPOSE 8501 8000

# Default command: run Streamlit
CMD ["streamlit", "run", "frontend/app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
