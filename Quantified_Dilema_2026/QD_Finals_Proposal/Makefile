SANDBOX_DIR := $(shell python3 config.py SANDBOX_DIR)
SUBMISSIONS_DIR := $(shell python3 config.py SUBMISSIONS_DIR)
DATA_DIR := $(shell python3 config.py DATA_DIR)

IMAGE_NAME := $(shell python3 config.py IMAGE_NAME)
CONTAINER_NAME := $(shell python3 config.py CONTAINER_NAME)

ROOT_SUBMISSIONS_DIR:= $(PWD)/$(SUBMISSIONS_DIR)
ROOT_DATA_DIR:= $(PWD)/$(DATA_DIR)
ROOT_SANDBOX_DIR := $(PWD)/$(SANDBOX_DIR)


.PHONY: help
help:
	@echo "Makefile commands:"
	@echo "  build-image    - Build the Docker image from the Dockerfile"
	@echo "  start          - Create and/or start the worker container"
	@echo "  stop           - Stop the worker container"
	@echo "  delete         - Delete the worker container"
	@echo "  restart        - Restart the worker container"
	@echo "  clean          - Cleanup everything (container and image)"
	@echo " "
	@echo "  run            - Run the main program"
	@echo " "
	@echo "  inspect        - Go into the running container"
	@echo "  ps             - Show running containers"
	@echo "  ps-all         - Show all containers (running + stopped)"
	@echo "  images         - Show docker images"

# ==========================
# Build Docker image
# ==========================
# Creates a image using the dockerfile in the current directory with the name specified in IMAGE_NAME variable
# Creates the submissions directory in the current directory if it doesn't exist already
# @ is used to suppress the command output
.PHONY: build
build:
	@echo "Building Docker image..."
	docker build -t $(IMAGE_NAME) -f Dockerfile .
	@echo "Build complete."
	@mkdir -p $(ROOT_SUBMISSIONS_DIR)

# ==========================
# Create and/or Start worker container from image
# ==========================
# || is if the first command fails, then execute the second command. | is used to pipe the output of the first command to the second command
.PHONY: start
start:
# Check if container already exists, then start it.
# Else create it.
	@if docker ps -a --format '{{.Names}}' | grep -q '^$(CONTAINER_NAME)$$'; then \
		echo "Container exists. Starting $(CONTAINER_NAME)..."; \
		docker start $(CONTAINER_NAME); \
	else \
		echo "Container does not exist. Creating $(CONTAINER_NAME)..."; \
		docker run -d \
			--name $(CONTAINER_NAME) \
			--network none \
			--memory 128m \
			--cpus 0.5 \
			-v $(ROOT_SUBMISSIONS_DIR):/app/$(SUBMISSIONS_DIR):ro \
			-v $(ROOT_DATA_DIR):/app/$(DATA_DIR):ro \
			-v $(ROOT_SANDBOX_DIR):/app/$(SANDBOX_DIR):ro \
			$(IMAGE_NAME) \
			sleep infinity; \
	fi

# ==========================
# Stop worker container
# ==========================
.PHONY: stop
stop:
	@echo "Stopping container $(CONTAINER_NAME)..."
	docker stop $(CONTAINER_NAME) 2>/dev/null || true

# ==========================
# Delete worker container
# ==========================
.PHONY: delete
delete:
	@echo "Deleting container $(CONTAINER_NAME)..."
	docker rm -f $(CONTAINER_NAME) 2>/dev/null || true

# ==========================
# Restart worker container
# ==========================
.PHONY: restart
restart: stop start

# ==========================
# Run's the main program
# ==========================
.PHONY: run
run:
	python3 main.py

# ==========================
# Cleanup everything
# ==========================
#python:3.11-slim is still there cashed locally
.PHONY: clean
clean: delete
	@echo "Removing image $(IMAGE_NAME)..."
	docker rmi $(IMAGE_NAME) 2>/dev/null || true

# ==========================
# Go into the running container
# ==========================
.PHONY: inspect
inspect:
	@echo "Entering container $(CONTAINER_NAME)..."
	docker exec -it $(CONTAINER_NAME) /bin/bash

# ==========================
# Show running containers
# ==========================
.PHONY: ps
ps:
	docker ps

# ==========================
# Show all containers (running + stopped)
# ==========================
.PHONY: ps-all
ps-all:
	docker ps -a

# ==========================
# Show docker images
# ==========================
.PHONY: images
images:
	docker images
