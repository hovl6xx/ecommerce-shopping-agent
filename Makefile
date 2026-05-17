.PHONY: dev dev-backend dev-frontend install init-data clean

install:
	pip install -r requirements.txt
	cd backend && pip install -r requirements.txt

init-data:
	cd backend && python scripts/generate_demo_data.py
	cd backend && python scripts/init_chroma.py

dev-backend:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	cd frontend && streamlit run app.py --server.port 8501

dev:
	@echo "Starting backend (port 8000) and frontend (port 8501)..."
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
	cd frontend && streamlit run app.py --server.port 8501

clean:
	rm -rf backend/__pycache__ backend/app/__pycache__ backend/app/*/__pycache__
	rm -rf frontend/__pycache__ frontend/*/__pycache__
