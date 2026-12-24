.PHONY: install lint build verify check preview

install:
	npm --prefix frontend ci

lint:
	npm --prefix frontend run lint

build:
	npm --prefix frontend run build

verify:
	test -s frontend/dist/index.html
	test -s frontend/dist/collections/index.html
	test -s frontend/dist/collections/early-computing/index.html
	test -s frontend/dist/assets/images/eniac-1971.webp
	test -s frontend/dist/assets/images/first-computer-bug-1947.webp
	test -s frontend/dist/assets/favicon.svg
	test -s frontend/dist/assets/style.css
	test -s frontend/dist/robots.txt
	@grep -qE '/assets/[^"[:space:]]+\.js' frontend/dist/index.html || \
		{ echo "ERROR: JavaScript link not found in index.html"; exit 1; }
	@grep -qE '/assets/[^"[:space:]]+\.css' frontend/dist/index.html || \
		{ echo "ERROR: CSS link not found in index.html"; exit 1; }
	@for asset in $$(grep -oE '/assets/[^"[:space:]]+\.(js|css)' frontend/dist/index.html); do \
		if [ ! -s "frontend/dist$$asset" ]; then \
			echo "ERROR: Asset missing or empty: $$asset"; \
			exit 1; \
		fi; \
		echo "OK: $$asset"; \
	done
	du -sh frontend/dist

check: lint build verify

preview:
	npm --prefix frontend run preview