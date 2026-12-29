# A box with everything the search page needs. It runs the same on every computer.
#   docker build -t aislerank .
#   docker run -p 8000:8000 aislerank
FROM python:3.13-slim
# Not as administrator: if somebody breaks in, they cannot change the system.
RUN useradd --create-home shopper
WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src src
RUN pip install --no-cache-dir -e ".[web]"
COPY data/validation.parquet data/validation.parquet
COPY models models
RUN chown shopper /app
USER shopper
# Read all products now, so that the first visitor does not have to wait.
RUN python -c "import pandas as pd; from aislerank.web import load_methods; p = pd.read_parquet('data/validation.parquet'); load_methods(dict(zip(p.product_id, p.text)))"
ENV HOST=0.0.0.0
EXPOSE 8000
HEALTHCHECK --start-period=30s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
CMD ["python", "-m", "aislerank.web"]
