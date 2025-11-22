.PHONY: install run-backend run-frontend clean

install:
	cd backend && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt
	cd frontend && npm install

run-backend:
	cd backend && source venv/bin/activate && uvicorn main:app --reload --port 8000

run-frontend:
	cd frontend && npm run dev

clean:
	rm -rf backend/venv
	rm -rf frontend/node_modules
