# Manutenção e publicação segura

## Estrutura

```
README.md                  apresentação e texto nativo
assets/                    SVGs versionados; nenhum serviço externo
  projects/                cards com links definidos no README
  activity/                painel público, desktop/mobile
data/profile.json          textos e chaves dos módulos
data/activity.json        snapshot datado e auditável
scripts/generate_assets.py gerador determinístico, Python padrão
scripts/sync_activity.py   consulta somente repositórios públicos
scripts/validate_profile.py validação estrutural e segurança
scripts/test_profile.py     testes unitários
.github/workflows/         validação e atualização sob revisão
```

### 1. Atualizar conteúdo

- Alterar o texto de `README.md`, em especial a tabela **Atualmente** e a formação após confirmação da conclusão. Não adicionar métricas sem evidência nem links de repositórios privados.
- Alterar `data/profile.json` ao modificar os títulos dos módulos, cards ou nome. Para alterações de layout/paleta, editar `scripts/generate_assets.py`.
- Gerar e validar:

```bash
python3 scripts/generate_assets.py
python3 scripts/validate_profile.py
python3 -m unittest discover -s scripts -p 'test_*.py' -v
```

Não editar os SVGs gerados diretamente. O comando `--check` garante que os arquivos correspondam a seus fontes.

### 2. Atualizar atividade pública

```bash
python3 scripts/sync_activity.py --fetch
python3 scripts/generate_assets.py
python3 scripts/validate_profile.py
```

A consulta usa apenas o endpoint de repositórios públicos de `Vitor-HenriqueAS`, sem token pessoal, sem endpoint autenticado de eventos privados, sem serviços de terceiros. Exclui o repositório do perfil. Linguagens (quando obtidas) são contagem de repositórios por linguagem principal, não linhas de código ou proficiência. Último push público informa data de push no repositório, não total de contribuições. Falhas de rede preservam o snapshot anterior. O snapshot inicial foi verificado via integração GitHub em 16/12/2026: 11 repositórios públicos, excluído o perfil; não havia dados de linguagem/data de push nos metadados retornados.

O workflow **Refresh public activity (review only)** (executado manualmente pela aba Actions, quando disponível) gera um artefato `public-profile-activity-review`, com JSON e dois SVGs. Baixe, revise os dados, copie os três arquivos correspondentes e faça commit em uma branch de revisão. Não é publicação automática: propositalmente usa `contents: read` e não escreve na `main`. A validação do perfil também só usa leitura. Os dois actions oficiais estão fixados por SHA completo; o checkout não persiste credenciais. Não há PAT, segredos customizados, execução de código em README, agendamento pago nem `git push` automatizado.

### 3. Publicar em branch dedicada

O pacote inclui `review/` com prévias, backup e relatório. **Copie apenas a pasta `repository/`**, não o diretório `review/`. O backup da versão anterior fica local e o histórico remoto também preserva o README original.

Exemplo em WSL/Linux (substitua o caminho do ZIP extraído):

```bash
git clone https://github.com/Vitor-HenriqueAS/Vitor-HenriqueAS.git
cd Vitor-HenriqueAS
git switch -c feat/v21-developer-interface
cp -a /caminho/do/V21-README-Premium/repository/. .
python3 scripts/generate_assets.py --check
python3 scripts/validate_profile.py
python3 -m unittest discover -s scripts -p 'test_*.py'
git status --short
git add README.md assets data scripts docs .github .gitignore
git commit -m "feat: introduce V21 developer interface profile"
git push -u origin feat/v21-developer-interface
```

Se já possuir o clone, execute os comandos a partir dele e não clone uma segunda vez. Confira que está na branch `feat/v21-developer-interface` e não na `main`. Extraia o ZIP preservando as subpastas ocultas `.github/` e `.gitignore`. No Windows, pode copiar os arquivos pelo Explorer para a pasta do clone, sem excluir nenhuma pasta existente. Não copie `.git` (o ZIP não inclui `.git`).

Valide o README pelo GitHub, na branch dedicada:

1. Abra o repositório e selecione a branch `feat/v21-developer-interface`.
2. Na visualização do arquivo `README.md`, confira cada SVG, os links e o `details` em desktop.
3. Valide tema claro/escuro e largura mobile. Verifique `picture` e `srcset`; se a fonte mobile não aparecer, o `img` de fallback deve funcionar e o texto nativo continua visível.
4. Teste a animação não essencial com redução de movimento ativada/desativada. Se não for suportada, não é bloqueador: a imagem estática funciona.
5. Confirme os destinos V21 Lab, LinkedIn e a demo documentada da Pokédex. Se a demo tiver sido retirada, remova apenas o link.
6. Abra Pull Request a partir da branch para `main`. Revise todos os arquivos (especialmente workflows/dados), confirme CI verde e **faça merge somente com aprovação explícita de Vitor**.
7. Após merge autorizado, acesse o perfil em nova janela ou faça `Ctrl+Shift+R`; confira versão nova e todos os assets. Não há cache Cloudflare neste perfil para purgar.

### 4. Rollback

Feche o PR antes do merge se a proposta não for aprovada. Depois de um merge autorizado, reverta o commit/PR com o recurso nativo de revert do GitHub. Não force push em `main`.
