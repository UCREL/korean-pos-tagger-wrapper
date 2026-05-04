.PHONY: lint
lint:
	@echo "Linting with Ruff:"
	@uv run ruff check --fix-only korean_tagging tests main.py
	@uv run ruff check korean_tagging tests main.py
	@echo "Type checking with Ty"
	@uv run ty check korean_tagging tests main.py
	@echo "Linting finished"

.PHONY: tests
tests:
	@uv run coverage run
	@uv run coverage report