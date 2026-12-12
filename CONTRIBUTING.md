# Contribuindo

Obrigado pelo interesse em contribuir com o django-crud-tarefas!

Este é um projeto de portfólio pessoal (projeto de estudo do curso da Alura), mas sugestões, correções e issues são bem-vindas.

## Como contribuir

1. Abra uma issue descrevendo o bug ou a melhoria antes de um PR grande, para alinhar o escopo.
2. Faça um fork do repositório e crie uma branch a partir da `main` com um nome descritivo (ex.: `fix-validacao-titulo`, `feat-paginacao-configuravel`).
3. Crie e ative um ambiente virtual, instale as dependências e rode as migrações:

```bash
pip install -r requirements.txt
python manage.py migrate
```

4. Rode os testes localmente antes de abrir o PR:

```bash
python manage.py test
```

5. Garanta que o CI (GitHub Actions) passe no seu PR — ele roda os testes automaticamente a cada push.

## Padrões do projeto

- Nunca commite segredos, credenciais ou chaves reais. `SECRET_KEY` já é lida de uma variável de ambiente (veja `config/settings.py`); use um `.env` local, nunca valores de produção no código.
- Valide os dados de entrada nos forms (`tarefas/forms.py`) em vez de confiar apenas no modelo.
- Siga a estrutura de apps já usada (`tarefas/models.py`, `forms.py`, `views.py`) em vez de concentrar tudo em um único arquivo.
- Adicione ou ajuste testes em `tarefas/tests.py` sempre que mudar um comportamento.
- Mensagens de commit claras e específicas (em inglês, seguindo o padrão já usado no histórico do repositório).

## Dúvidas

Abra uma issue — toda sugestão de melhoria é bem-vinda.
