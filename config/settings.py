import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Em produção, defina a variável de ambiente SECRET_KEY com um valor seguro
# e exclusivo (por exemplo, via `export SECRET_KEY=...` ou no provedor de
# hospedagem). O valor abaixo é usado apenas como fallback para
# desenvolvimento local e nunca deve ser usado em produção.
SECRET_KEY = os.environ.get(
    "SECRET_KEY", "django-insecure-troque-esta-chave-em-producao-apenas-para-dev-local"
)

# Em produção, defina a variável de ambiente DEBUG=False (ou simplesmente
# não defina, pois o padrão já é False). DEBUG=True nunca deve ser usado em
# produção, pois expõe informações sensíveis (código-fonte, variáveis,
# configurações) em páginas de erro.
DEBUG = os.environ.get("DEBUG", "False") == "True"

# Em produção, defina a variável de ambiente ALLOWED_HOSTS com os hosts
# permitidos separados por vírgula (ex.: "meusite.com,www.meusite.com").
# Sem essa variável a lista fica vazia, o que é seguro para desenvolvimento
# local com DEBUG=True, mas precisa ser configurado antes do deploy.
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("ALLOWED_HOSTS", "").split(",")
    if host.strip()
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "tarefas",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

LANGUAGE_CODE = "pt-br"

TIME_ZONE = "America/Sao_Paulo"

USE_I18N = True

USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
