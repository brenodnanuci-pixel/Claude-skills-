# Configurar a publicação no Instagram

Feito uma vez. Leva uns 20 minutos.

1. **Conta profissional.** No app do Instagram: Configurações > Tipo de conta
   e ferramentas > Mudar para conta profissional (Criador ou Empresa).
2. **Página do Facebook ligada à conta.** Na Central de Contas da Meta, ligue o
   Instagram a uma Página do Facebook sua (pode criar uma só para isso).
3. **App na Meta.** Em https://developers.facebook.com/apps crie um app do tipo
   "Empresa" e adicione o produto "Instagram" (API com login do Facebook).
   Enquanto o app estiver em modo de desenvolvimento, você publica só na sua
   própria conta, que é o que precisamos. Não precisa de revisão da Meta.
4. **Token.** No Graph API Explorer (https://developers.facebook.com/tools/explorer),
   escolha o app, clique em "Generate Access Token" e marque as permissões
   `instagram_basic`, `instagram_content_publish`, `pages_show_list` e
   `pages_read_engagement` (e `business_management` se a Página estiver num
   portfólio empresarial). Esse token vale 1 hora: troque por um de 60 dias no
   Access Token Debugger (https://developers.facebook.com/tools/debug/accesstoken),
   botão "Extend Access Token".
5. **ID da conta do Instagram.** No Explorer, rode
   `me/accounts?fields=instagram_business_account{id,username}` e copie o `id`
   de dentro de `instagram_business_account`.
6. **Salvar.** Crie `~/.claude/instagram/.env` no computador onde o agente roda:

   ```
   IG_USER_ID=1784...
   IG_ACCESS_TOKEN=EAAG...
   ```

   Não cole o token no chat nem faça commit desse arquivo.
7. **Testar.** `python3 .claude/skills/ig-publish/publish.py algum-video.mp4 --caption teste`
   sem `--confirm` só confere o token e a cota, e não publica nada.

O token de 60 dias expira: quando o script der erro 190, repita os passos 4 e 6.
A Meta permite até 100 publicações por conta a cada 24 horas.
