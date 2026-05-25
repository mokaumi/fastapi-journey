# 1. Start with an official lightweight Python runtime environment
FROM python:3.10-slim

# 2. Set the internal working directory inside the container box
WORKDIR /app

# 3. Copy our dependencies list file into the container box
COPY requirements.txt .

# 4. Install the application dependencies directly inside the clean box
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy all our local python files into the container box
COPY . .

# 6. Expose port 8000 so the container network can listen to traffic
EXPOSE 8000

# 7. The startup command execution that fires up our API server inside the box
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
