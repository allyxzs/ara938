.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara938 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara938 demo

grafico:
	./bin/ara938 grafico assets/grafico.svg

serve:
	./bin/ara938 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara938 grafico /tmp/ara938-grafico-check.svg
	diff assets/grafico.svg /tmp/ara938-grafico-check.svg
	./bin/ara938 demo > /dev/null
	./bin/ara938 auditar exemplo/conselho.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
