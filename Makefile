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
	test -s frontend/dist/robots.txt
	du -sh frontend/dist

check: lint build verify

preview:
	npm --prefix frontend run preview