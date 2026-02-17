# Start from an official Python image
# "slim" means it's a smaller version without extras we don't need
FROM python:3.12-slim

# Set the working directory inside the container
WORKDIR /app

# Copy requirements first — Docker caches this layer separately.
# This means if you change your code but not requirements.txt,
# Docker won't re-run pip install. Saves a lot of time on rebuilds.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the backend code
COPY . .

# Start the server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
