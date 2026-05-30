.PHONY: help mac-verify ubuntu-verify backend frontend ubuntu-build-gazebo ubuntu-start clean

BACKEND_HOST ?= 127.0.0.1
BACKEND_PORT ?= 8000
FRONTEND_HOST ?= 127.0.0.1
FRONTEND_PORT ?= 5173
SIM_VEHICLE ?= gazebo_iris
SIM_WORLD ?= iris_runway
QGC_IP ?= 127.0.0.1
QGC_PORT ?= 14550
HERELINK_IP ?=
HERELINK_PORT ?= 14550

help:
	@echo "Ghazebo Multicopter Simulator"
	@echo ""
	@echo "Available targets:"
	@echo "  mac-verify            Verify macOS development prerequisites"
	@echo "  ubuntu-verify         Verify Ubuntu 22.04 deployment prerequisites"
	@echo "  backend               Start FastAPI backend"
	@echo "  frontend              Start React/Vite frontend"
	@echo "  ubuntu-build-gazebo   Build upstream ardupilot_gazebo"
	@echo "  ubuntu-start          Start full Ubuntu simulator"
	@echo "  clean                 Remove generated runtime artifacts"
	@echo ""
	@echo "ubuntu-start overrides:"
	@echo "  SIM_VEHICLE=custom_quad SIM_WORLD=training_field QGC_IP=127.0.0.1"
	@echo "  HERELINK_IP=<actual-herelink-ip>"

mac-verify:
	./scripts/mac/verify_mac.sh

ubuntu-verify:
	./scripts/ubuntu/verify_ubuntu.sh

backend:
	uvicorn backend.main:app --reload --host $(BACKEND_HOST) --port $(BACKEND_PORT)

frontend:
	cd frontend && npm run dev -- --host $(FRONTEND_HOST) --port $(FRONTEND_PORT)

ubuntu-build-gazebo:
	./scripts/ubuntu/build_ardupilot_gazebo.sh

ubuntu-start:
	./scripts/ubuntu/start_full_sim.sh --vehicle $(SIM_VEHICLE) --world $(SIM_WORLD) --qgc-ip $(QGC_IP) --qgc-port $(QGC_PORT) $(if $(HERELINK_IP),--herelink-ip $(HERELINK_IP) --herelink-port $(HERELINK_PORT),)

clean:
	@echo "Removing generated frontend build output and runtime logs"
	@find logs -mindepth 1 ! -name ".gitkeep" -exec rm -rf {} +
	@find reports -mindepth 1 ! -name ".gitkeep" -exec rm -rf {} +
	@rm -rf frontend/dist
