# Checklist de revisão: Python

- Tipagem em tudo que é público; `mypy` limpo; sem `Any` sem motivo; `TypedDict`/`dataclass`/`pydantic` na fronteira.
- `async` de ponta a ponta: nada de `time.sleep`, `requests` ou I/O de arquivo grande no event loop; CPU pesada em thread/processo.
- Exceções: sem `except:` ou `except Exception: pass`; `raise ... from e` para manter a causa; exceção de domínio própria.
- Argumento padrão mutável (`def f(x=[])`) é bug.
- Recursos com `with`/`async with`; sessões de banco com escopo de transação claro.
- Datas com `datetime.now(tz=...)`; nunca `utcnow()` ingênuo.
- SQL só parametrizado; `subprocess` sem `shell=True` com entrada externa.
- `logging.getLogger(__name__)`, sem `print`; nada de segredo ou dado pessoal nas mensagens.
- Testes com `pytest`: fixtures pequenas, `parametrize` para tabelas de casos, sem rede (`httpx.MockTransport`, dublês).
