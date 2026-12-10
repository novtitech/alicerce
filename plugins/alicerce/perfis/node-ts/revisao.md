# Checklist de revisão: Node.js / TypeScript

- `strict` ligado; sem `any` (use `unknown` e valide); `as` só depois de validar; `satisfies` para conferir formato.
- Tipos externos derivados do schema de validação (ex.: `z.infer`), não de uma interface paralela.
- `switch` exaustivo com `never` no `default`.
- Promises: nada de promise solta (sem `await` nem `.catch`); `Promise.all` com limite em fan-out grande; timeout em `fetch` (`AbortSignal.timeout`).
- Erros: `throw` de `Error` (ou subclasse) com causa; resposta HTTP sem stack.
- React: sem copiar prop para `useState`; `useEffect` não é para buscar dados nem derivar estado; chaves estáveis em listas; nada de `dangerouslySetInnerHTML` com dado do usuário.
- Server actions e route handlers validam entrada e autorização como qualquer API.
- Igualdade com `===`; números monetários em centavos inteiros ou decimal.
