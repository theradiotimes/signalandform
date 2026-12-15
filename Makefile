
.PHONY: test build verify check preview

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

check: test verify

preview:
	uv run --locked python -m http.server 8000 --bind 127.0.0.1 --directory build
