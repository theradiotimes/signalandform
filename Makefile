
.PHONY: test build verify check preview lint typecheck

test:
	uv run --locked python -m unittest discover -s tests -v

build:
	uv run --locked python scripts/build.py

verify: build
	test -s build/index.html
	test -s build/collections/index.html
	test -s build/assets/style.css
	test -s build/assets/images/eniac-1971.webp
	test -s build/robots.txt
	test -s build/assets/reveal.js
	test -s build/collections/early-computing/index.html
	test -s build/assets/images/first-computer-bug-1947.webp
	test -s build/assets/kinetic.js
	test -s build/assets/viewer.js
	test -s build/assets/favicon.svg

check: lint typecheck test verify

preview:
	uv run --locked python -m http.server 8000 --bind 127.0.0.1 --directory build

lint:
	uv run --locked ruff check scripts tests
	uv run --locked ruff format --check scripts tests

typecheck:
	uv run --locked mypy scripts tests