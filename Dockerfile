FROM python:3.12.10

ENV POETRY_VERSION=1.7.0
RUN apt update
RUN pip3 install poetry==$POETRY_VERSION

WORKDIR /var/project


COPY ./pyproject.toml ./
COPY ./poetry.lock ./

RUN poetry config virtualenvs.create false

RUN poetry install --no-interaction --no-ansi --no-root

COPY ./ ./

# без этого шага admin-cli будет недоступен
RUN poetry install --only-root --no-interaction --no-ansi

ENV PYTHONPATH = ${PYTHONPATH}:/var/project:/var/project/app
WORKDIR /var/project/app
