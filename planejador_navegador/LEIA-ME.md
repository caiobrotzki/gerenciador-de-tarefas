# Planejador com salvamento no navegador

Esta versão guarda as tarefas no localStorage. O Python entrega a página e não recebe as tarefas. Reiniciar ou suspender o serviço Render não apaga a agenda do navegador. Não usa SQLite, disco persistente, usuário ou senha do servidor.

## Publicar no Render Free

1. Envie os arquivos desta pasta para um repositório no GitHub, incluindo .python-version e .gitignore.
2. No painel do Render, escolha New > Web Service, conecte o repositório e selecione Free.
3. Configure Language como Python 3. Root Directory fica vazio se app.py estiver na raiz do repositório; se enviou a pasta inteira, use planejador_navegador.
4. Build Command: `pip install -r requirements.txt`
5. Start Command: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --access-logfile -`
6. Health Check Path: `/healthz`.
7. Não precisa configurar DATABASE_PATH, APP_USERNAME, APP_PASSWORD nem adicionar disco. Se estiver atualizando o serviço anterior, remova essas variáveis para evitar confusão.
8. Clique Deploy Web Service e abra o endereço HTTPS quando estiver Live.

As datas seguem o horário do dispositivo. A interface é pública, mas cada navegador guarda sua própria agenda; não existe uma agenda compartilhada no servidor. Quem usar o mesmo perfil do navegador poderá acessar as tarefas. Não há sincronização entre computador e celular.

## Cuidados com o armazenamento

- Use sempre o mesmo endereço HTTPS, navegador e perfil. Trocar domínio/subdomínio cria outro armazenamento: exporte antes e importe no novo endereço.
- Fechar e reabrir a página normalmente preserva as tarefas. Limpar dados do site, remover o perfil ou políticas de limpeza do navegador podem apagá-las. Não é garantia de backup permanente.
- Em janela anônima, os dados são temporários. Em armazenamento bloqueado ou cheio, o aplicativo informa a falha e não confirma o salvamento.
- Use Exportar backup para baixar um JSON. Guarde-o fora do navegador. Importar backup substitui a agenda atual após confirmação; exporte a agenda atual primeiro.
- Backups contêm os dados das tarefas sem criptografia. Esta versão não importa automaticamente o SQLite da versão anterior.
- Não há modo offline instalado: abrir o site ainda exige conexão. O salvamento acontece localmente depois que a página carrega.
- Evite editar simultaneamente em várias abas: as abas recebem atualizações, mas alterações simultâneas podem disputar o mesmo armazenamento.

## Conferir

Crie uma tarefa, recarregue e confira se continua lá. Feche e reabra o navegador. Exporte um backup, exclua a tarefa e importe o backup. No outro navegador, a agenda deve começar vazia.

## Executar localmente

Com Python instalado, execute na pasta:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Abra http://127.0.0.1:8000. Tarefas desse endereço local não aparecem automaticamente no Render: use exportação e importação.
