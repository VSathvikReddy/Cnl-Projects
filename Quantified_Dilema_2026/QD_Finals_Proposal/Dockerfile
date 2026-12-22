# Base Python image
FROM python:3.11-slim

# Create a non-root user
RUN useradd -m runner

# Install allowed libraries
# RUN pip install --no-cache-dir \
#     numpy \
#     pandas \
#     scipy
# Set working directory inside container
WORKDIR /app

# Switch to non-root user
USER runner

# Default command (can be overridden)
CMD ["sleep", "infinity"]
