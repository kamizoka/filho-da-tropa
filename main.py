import discord
from discord.ext import commands
import os, random, asyncio, threading, json, base64, time, urllib.request, urllib.error
from flask import Flask
from dotenv import load_dotenv
load_dotenv()
TOKEN = os.getenv("TOKEN")
app = Flask(__name__)
@app.route("/")
def home():
    return "GAMESTUNG BOT ON"
def rodar_site():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
def keep_alive():
    threading.Thread(target=rodar_site, daemon=True).start()
intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.guilds = True
bot = commands.Bot(command_prefix="!", intents=intents)
# ---------- PERSISTENCIA NO GITHUB (pra nao perder creditos nas atualizacoes) ----------
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GITHUB_REPO = os.getenv("GITHUB_REPO", "Kamizoka/filho-da-tropa")
GITHUB_BRANCH = os.getenv("GITHUB_BRANCH", "main")
_CACHE = {}
_CACHE_TEMPO = {}
def _gh_headers():
    h = {"Accept": "application/vnd.github+json", "User-Agent": "GAMESTUNG-Bot"}
    if GITHUB_TOKEN: h["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    return h
def _gh_ler(arquivo):
    if not GITHUB_TOKEN or not GITHUB_REPO: return None
    url = f"https://api.github.com/repos/{GITHUB_REPO}/contents/{arquivo}?ref={GITHUB_BRANCH}"
    req = urllib.request.Request(url, headers=_gh_headers(), method="GET")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.loads(r.read().decode("utf-8"))
            c = d.get("content","")
            if not c: return {}
            t = base64.b64decode(c).decode("utf-8")
            return json.loads(t) if t.strip() else {}
    except Exception: return None
def _gh_sha(arquivo):
    if not GITHUB_TOKEN or not GITHUB_REPO: return None
    url = f"https://api.github.com/repos/{GITHUB_REPO}/contents/{arquivo}?ref={GITHUB_BRANCH}"
    req = urllib.request.Request(url, headers=_gh_headers(), method="GET")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read().decode("utf-8")).get("sha")
    except Exception: return None
def _gh_salvar(arquivo, dados):
    if not GITHUB_TOKEN or not GITHUB_REPO: return False
    txt = json.dumps(dados, ensure_ascii=False, indent=2)
    b64 = base64.b64encode(txt.encode("utf-8")).decode("utf-8")
    sha = _gh_sha(arquivo)
    payload = {"message": f"Atualiza {arquivo} - GAMESTUNG - nao apagar", "content": b64, "branch": GITHUB_BRANCH}
    if sha: payload["sha"] = sha
    url = f"https://api.github.com/repos/{GITHUB_REPO}/contents/{arquivo}"
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={**_gh_headers(), "Content-Type": "application/json"}, method="PUT")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            print(f"[GitHub] Salvo {arquivo} {r.status}"); return True
    except Exception as e:
        print(f"[GitHub] Erro {arquivo}: {e}"); return False
def _gh_salvar_thread(arquivo, dados):
    copia = json.loads(json.dumps(dados, ensure_ascii=False))
    threading.Thread(target=_gh_salvar, args=(arquivo, copia), daemon=True).start()
def _gh_carregar_thread(arquivo):
    def _c():
        d = _gh_ler(arquivo)
        if d is not None:
            _CACHE[arquivo] = d
            try:
                with open(arquivo, "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False, indent=2)
            except Exception: pass
    threading.Thread(target=_c, daemon=True).start()
def carregar_json(arquivo):
    if arquivo in _CACHE: return json.loads(json.dumps(_CACHE[arquivo], ensure_ascii=False))
    try:
        with open(arquivo, "r", encoding="utf-8") as f:
            d = json.load(f); _CACHE[arquivo] = d; _gh_carregar_thread(arquivo); return d
    except Exception: pass
    d = _gh_ler(arquivo)
    if d is not None:
        _CACHE[arquivo] = d
        try:
            with open(arquivo, "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False, indent=2)
        except Exception: pass
        return json.loads(json.dumps(d, ensure_ascii=False))
    return {}
def salvar_json(arquivo, dados):
    _CACHE[arquivo] = json.loads(json.dumps(dados, ensure_ascii=False))
    try:
        with open(arquivo, "w", encoding="utf-8") as f: json.dump(dados, f, ensure_ascii=False, indent=2)
    except Exception as e: print(f"Erro salvar local {arquivo}: {e}")
    agora = time.time(); ultimo = _CACHE_TEMPO.get(arquivo, 0)
    if agora - ultimo >= 5:
        _CACHE_TEMPO[arquivo] = agora; _gh_salvar_thread(arquivo, dados)
    else:
        def _dep():
            time.sleep(6); _gh_salvar(arquivo, dados)
        threading.Thread(target=_dep, daemon=True).start()
# ---------- DADOS / CREDITOS ----------
ARQUIVO_DADOS = "gamestung.json"
CREDITO_INICIAL = 100
def carregar_dados(): return carregar_json(ARQUIVO_DADOS)
def salvar_dados(d): salvar_json(ARQUIVO_DADOS, d)
def get_user(dados, user):
    users = dados.setdefault("users", {})
    u = users.get(str(user.id))
    if not u:
        u = {"nome": user.display_name, "creditos": CREDITO_INICIAL, "vitorias": 0, "vitorias_rinha": 0, "jogos": 0}
        users[str(user.id)] = u; salvar_dados(dados)
    u["nome"] = user.display_name
    return u
def registrar_no_servidor(dados, guild_id, user_id):
    if guild_id is None: return
    guilds = dados.setdefault("guilds", {})
    lista = guilds.setdefault(str(guild_id), [])
    if str(user_id) not in lista: lista.append(str(user_id)); salvar_dados(dados)
async def apagar_comando(ctx):
    try: await ctx.message.delete()
    except Exception: pass
def embed_perfil(user, u):
    emb = discord.Embed(title=f"👤 PERFIL - {user.display_name.upper()}", description=f"{user.mention}", color=0xFFD700)
    emb.add_field(name="💰 Creditos", value=f"**{u['creditos']}**", inline=True)
    emb.add_field(name="🏆 Vitorias", value=f"**{u['vitorias']}**", inline=True)
    emb.add_field(name="🐍 Vitorias na Rinha", value=f"**{u.get('vitorias_rinha',0)}**", inline=True)
    emb.add_field(name="🎮 Jogos jogados", value=f"**{u.get('jogos',0)}**", inline=False)
    emb.set_footer(text="GAMESTUNG - Sem derrota, so vitoria conta.")
    return emb
@bot.event
async def on_ready():
    print(f"Logado como {bot.user} - GAMESTUNG")
    _gh_carregar_thread(ARQUIVO_DADOS)

# ---------- COMANDOS BASICOS ----------
@bot.command(name="ajuda")
async def ajuda(ctx):
    await apagar_comando(ctx)
    texto = (
        "**🎮 GAMESTUNG - COMANDOS**\n\n"
        "**!perfil** - Teu perfil completo, creditos e vitorias\n"
        "**!bal** - Quanto de credito tu tem\n"
        "**!rank** / **!ranklocal** - Rank do servidor, 10 por pagina\n"
        "**!rankglobal** - Rank de todos os servidores, so top 10\n"
        "**!rinha <valor>** - Cria uma rinha apostando esse valor. Ex: `!rinha 10`\n"
        "**!daily** - Pega 10 creditos gratis, a cada 24h\n\n"
        "Rinha: quem criar da GO ou comeca sozinha em 2 min. Vencedor aleatorio leva tudo.\n"
        "Com 0 creditos tu nao joga. Ninguem pode dar credito pra ninguem."
    )
    # So pra ela: manda no DM e apaga a confirmacao do chat
    try:
        await ctx.author.send(texto)
        msg = await ctx.send(f"{ctx.author.mention} Te mandei os comandos no DM! 👀", delete_after=5)
    except Exception:
        msg = await ctx.send(texto, delete_after=20)
@bot.command(name="perfil")
async def perfil(ctx, member: discord.Member = None):
    await apagar_comando(ctx)
    alvo = member or ctx.author
    dados = carregar_dados(); registrar_no_servidor(dados, ctx.guild.id if ctx.guild else None, alvo.id)
    u = get_user(dados, alvo); salvar_dados(dados)
    await ctx.send(embed=embed_perfil(alvo, u))
@bot.command(name="bal")
async def bal(ctx):
    await apagar_comando(ctx)
    dados = carregar_dados(); registrar_no_servidor(dados, ctx.guild.id if ctx.guild else None, ctx.author.id)
    u = get_user(dados, ctx.author); salvar_dados(dados)
    await ctx.send(f"{ctx.author.mention} 💰 Tu tem **{u['creditos']} creditos**.", delete_after=10)
@bot.command(name="daily")
async def daily(ctx):
    await apagar_comando(ctx)
    dados = carregar_dados(); registrar_no_servidor(dados, ctx.guild.id if ctx.guild else None, ctx.author.id)
    u = get_user(dados, ctx.author)
    agora = int(time.time())
    ultimo = u.get("ultimo_daily", 0)
    falta = 86400 - (agora - ultimo)
    if ultimo != 0 and falta > 0:
        horas = falta // 3600
        minutos = (falta % 3600) // 60
        segundos = falta % 60
        await ctx.send(f"{ctx.author.mention} ⏰ Calma! Tu ja pegou teu daily hoje.\nVolta em **{horas}h {minutos}min {segundos}s** pra pegar de novo!", delete_after=10)
        return
    u["creditos"] = u.get("creditos", 0) + 10
    u["ultimo_daily"] = agora
    salvar_dados(dados)
    await ctx.send(f"{ctx.author.mention} 🎁 **+10 creditos!** Daily pegado!\n💰 Tu agora tem **{u['creditos']} creditos**. Volta em 24h pra pegar de novo!")
@bot.command(name="backup")
@commands.has_permissions(administrator=True)
async def backup(ctx):
    await apagar_comando(ctx)
    salvar_dados(carregar_dados())
    await ctx.send("✅ Backup do GAMESTUNG feito no GitHub!", delete_after=10)
@bot.command(name="restaurar")
@commands.has_permissions(administrator=True)
async def restaurar(ctx):
    await apagar_comando(ctx)
    _CACHE.clear()
    d = carregar_dados()
    await ctx.send(f"✅ Restaurado! Usuarios salvos: **{len(d.get('users',{}))}**", delete_after=10)
# ---------- RANK ----------
class RankView(discord.ui.View):
    def __init__(self, lista, titulo, pagina=0):
        super().__init__(timeout=120)
        self.lista = lista; self.titulo = titulo; self.pagina = pagina
        self.total_paginas = max(1, (len(lista) + 9) // 10)
        self.atualizar_botoes()
    def atualizar_botoes(self):
        self.clear_items()
        if self.total_paginas <= 1: return
        b1 = discord.ui.Button(label="◀ Anterior", style=discord.ButtonStyle.gray, disabled=(self.pagina == 0))
        b2 = discord.ui.Button(label="Proximo ▶", style=discord.ButtonStyle.blurple, disabled=(self.pagina >= self.total_paginas - 1))
        async def ant(interaction):
            await interaction.response.defer()
            self.pagina = max(0, self.pagina - 1); self.atualizar_botoes()
            await interaction.message.edit(embed=self.embed_pagina(), view=self)
        async def prox(interaction):
            await interaction.response.defer()
            self.pagina = min(self.total_paginas - 1, self.pagina + 1); self.atualizar_botoes()
            await interaction.message.edit(embed=self.embed_pagina(), view=self)
        b1.callback = ant; b2.callback = prox
        self.add_item(b1); self.add_item(b2)
    def embed_pagina(self):
        inicio = self.pagina * 10; fim = inicio + 10
        emb = discord.Embed(title=self.titulo, description=f"Pagina **{self.pagina+1}/{self.total_paginas}** - Ordenado por creditos, desempate por vitorias", color=0xFFD700)
        texto = ""
        medalhas = ["🥇","🥈","🥉"]
        for i, (uid, u) in enumerate(self.lista[inicio:fim], start=inicio+1):
            med = medalhas[i-1] if i <= 3 else f"{i}."
            texto += f"{med} **{u['nome']}** - 💰 **{u['creditos']}** | 🏆 {u['vitorias']} vitorias\n"
        emb.add_field(name="Ranking", value=texto or "Ninguem ainda!", inline=False)
        return emb
def ordenar(lista):
    # Creditos primeiro, vitorias desempatam
    return sorted(lista, key=lambda x: (x[1].get("creditos",0), x[1].get("vitorias",0)), reverse=True)
@bot.command(name="rank", aliases=["ranklocal"])
async def rank_local(ctx):
    await apagar_comando(ctx)
    dados = carregar_dados()
    if not ctx.guild:
        await ctx.send("Rank local so funciona dentro de um servidor!", delete_after=5); return
    registrar_no_servidor(dados, ctx.guild.id, ctx.author.id)
    ids = dados.get("guilds", {}).get(str(ctx.guild.id), [])
    users = dados.get("users", {})
    lista = [(uid, users[uid]) for uid in ids if uid in users]
    lista = ordenar(lista)
    if not lista:
        await ctx.send("Ninguem jogou aqui ainda!", delete_after=5); return
    view = RankView(lista, f"🏆 RANK LOCAL - {ctx.guild.name.upper()}")
    await ctx.send(embed=view.embed_pagina(), view=view)
@bot.command(name="rankglobal")
async def rank_global(ctx):
    await apagar_comando(ctx)
    dados = carregar_dados(); registrar_no_servidor(dados, ctx.guild.id if ctx.guild else None, ctx.author.id)
    users = dados.get("users", {})
    lista = ordenar(list(users.items()))[:10]
    if not lista:
        await ctx.send("Ninguem jogou ainda!", delete_after=5); return
    emb = discord.Embed(title="🌍 RANK GLOBAL - TOP 10", description="De todos os servidores onde o GAMESTUNG esta", color=0xFFD700)
    texto = ""; medalhas = ["🥇","🥈","🥉"]
    for i, (uid, u) in enumerate(lista, start=1):
        med = medalhas[i-1] if i <= 3 else f"{i}."
        texto += f"{med} **{u['nome']}** - 💰 **{u['creditos']}** | 🏆 {u['vitorias']} vitorias\n"
    emb.add_field(name="Top 10", value=texto, inline=False)
    await ctx.send(embed=emb)

# ---------- RINHA ----------
ANIMAIS = ["🐍","🦁","🐯","🐺","🦂","🐊","🦅","🐻","🐗","🦍","🐉","🦈","🐆","🦊","🐴","🦏","🐘","🦖","🐙","🐝"]
rinha_ativa = {}  # canal_id -> rinha
rinha_lock = asyncio.Lock()
def animal_disponivel(usados):
    livres = [a for a in ANIMAIS if a not in usados]
    return random.choice(livres) if livres else random.choice(ANIMAIS)
def embed_rinha(rinha, titulo="🐍 RINHA - GAMESTUNG"):
    aposta = rinha["aposta"]; jogadores = rinha["jogadores"]
    pote = aposta * len(jogadores)
    desc = f"**Aposta:** 💰 **{aposta}** por pessoa\n**Pote:** 💰 **{pote}**\n**Criador:** {rinha['criador_mention']}\n\n**Jogadores ({len(jogadores)}):**\n"
    for j in jogadores:
        desc += f"{j['animal']} <@{j['id']}> - {j['nome']}\n"
    desc += f"\n⏰ Comeca sozinha em **2 min** ou quando o criador der **GO**!"
    emb = discord.Embed(title=titulo, description=desc, color=0xFF4500)
    emb.set_footer(text="GAMESTUNG - Vencedor aleatorio leva tudo!")
    return emb
class RinhaView(discord.ui.View):
    def __init__(self, canal_id):
        super().__init__(timeout=None)
        self.canal_id = canal_id
    @discord.ui.button(label="✅ ENTRAR NA RINHA", style=discord.ButtonStyle.green)
    async def entrar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        async with rinha_lock:
            rinha = rinha_ativa.get(self.canal_id)
            if not rinha or rinha.get("finalizada"):
                await interaction.followup.send("Nao tem rinha aberta aqui!", ephemeral=True); return
            if any(j["id"] == interaction.user.id for j in rinha["jogadores"]):
                await interaction.followup.send("Tu ja ta na rinha!", ephemeral=True); return
            dados = carregar_dados(); registrar_no_servidor(dados, interaction.guild.id if interaction.guild else None, interaction.user.id)
            u = get_user(dados, interaction.user)
            if u["creditos"] < rinha["aposta"]:
                await interaction.followup.send(f"Tu tem **{u['creditos']}** creditos, precisa de **{rinha['aposta']}** pra entrar!", ephemeral=True); return
            u["creditos"] -= rinha["aposta"]; salvar_dados(dados)
            animal = animal_disponivel([j["animal"] for j in rinha["jogadores"]])
            rinha["jogadores"].append({"id": interaction.user.id, "nome": interaction.user.display_name, "animal": animal})
            banner = rinha.get("banner_msg")
        await interaction.followup.send(f"Tu entrou! {animal} Aposta de **{rinha['aposta']}** descontada. Pote agora: **{rinha['aposta'] * len(rinha['jogadores'])}**", ephemeral=True)
        if banner:
            try: await banner.edit(embed=embed_rinha(rinha), view=self)
            except Exception: pass
    @discord.ui.button(label="▶️ GO - COMECAR AGORA", style=discord.ButtonStyle.red)
    async def go(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        async with rinha_lock:
            rinha = rinha_ativa.get(self.canal_id)
            if not rinha or rinha.get("finalizada"):
                await interaction.followup.send("Nao tem rinha aberta!", ephemeral=True); return
            if interaction.user.id != rinha["criador_id"]:
                await interaction.followup.send("So quem criou a rinha pode dar GO!", ephemeral=True); return
            if len(rinha["jogadores"]) < 2:
                await interaction.followup.send("Precisa de pelo menos 2 pra comecar! Chama mais gente.", ephemeral=True); return
            rinha["finalizada"] = True
        await finalizar_rinha(rinha)
async def finalizar_rinha(rinha):
    canal_id = rinha["canal_id"]
    canal = bot.get_channel(canal_id)
    banner = rinha.get("banner_msg")
    # Apaga o banner antigo e manda um novo com o resultado - sem duplicar
    if banner:
        try: await banner.delete()
        except Exception: pass
    if len(rinha["jogadores"]) < 2:
        # Reembolsa se nao teve jogo
        dados = carregar_dados()
        for j in rinha["jogadores"]:
            u = dados.get("users", {}).get(str(j["id"]))
            if u: u["creditos"] += rinha["aposta"]
        salvar_dados(dados)
        if canal: await canal.send("❌ Rinha cancelada, nao tinha jogador suficiente. Creditos devolvidos!")
        rinha_ativa.pop(canal_id, None); return
    vencedor = random.choice(rinha["jogadores"])
    pote = rinha["aposta"] * len(rinha["jogadores"])
    dados = carregar_dados()
    # Acha o objeto do usuario vencedor pra atualizar
    for j in rinha["jogadores"]:
        registrar_no_servidor(dados, rinha.get("guild_id"), j["id"])
    # Precisa de um Member/User pra get_user - usa o nome salvo, cria/atualiza direto
    uid_v = str(vencedor["id"])
    users = dados.setdefault("users", {})
    uv = users.get(uid_v)
    if not uv:
        uv = {"nome": vencedor["nome"], "creditos": CREDITO_INICIAL, "vitorias": 0, "vitorias_rinha": 0, "jogos": 0}; users[uid_v] = uv
    uv["creditos"] += pote; uv["vitorias"] += 1; uv["vitorias_rinha"] = uv.get("vitorias_rinha",0) + 1; uv["jogos"] = uv.get("jogos",0) + 1; uv["nome"] = vencedor["nome"]
    for j in rinha["jogadores"]:
        if str(j["id"]) != uid_v:
            uj = users.get(str(j["id"]))
            if uj: uj["jogos"] = uj.get("jogos",0) + 1
    salvar_dados(dados)
    lista = "\n".join([f"{j['animal']} <@{j['id']}>" for j in rinha["jogadores"]])
    emb = discord.Embed(title="🏆 RINHA FINALIZADA!", description=f"**VENCEDOR:** {vencedor['animal']} <@{vencedor['id']}> **{vencedor['nome']}**\n\n💰 Levou **{pote} creditos** de todo mundo!\n\n**Jogaram:**\n{lista}", color=0xFFD700)
    emb.add_field(name="Saldo do vencedor agora", value=f"💰 **{uv['creditos']} creditos** | 🏆 {uv['vitorias']} vitorias", inline=False)
    if canal: await canal.send(embed=emb)
    rinha_ativa.pop(canal_id, None)
async def auto_start_rinha(canal_id):
    await asyncio.sleep(120)
    async with rinha_lock:
        rinha = rinha_ativa.get(canal_id)
        if not rinha or rinha.get("finalizada"): return
        rinha["finalizada"] = True
    await finalizar_rinha(rinha)
@bot.command(name="rinha")
async def rinha(ctx, valor: str = None):
    await apagar_comando(ctx)
    if valor is None:
        await ctx.send("Usa assim: `!rinha 10` - 10 e o quanto cada um aposta!", delete_after=8); return
    try: aposta = int(valor)
    except Exception:
        await ctx.send("A aposta tem que ser um numero! Ex: `!rinha 10`", delete_after=8); return
    if aposta <= 0:
        await ctx.send("A aposta tem que ser maior que 0!", delete_after=8); return
    async with rinha_lock:
        if ctx.channel.id in rinha_ativa and not rinha_ativa[ctx.channel.id].get("finalizada"):
            await ctx.send("Ja tem uma rinha rolando aqui! Entra nela ou espera acabar.", delete_after=8); return
        dados = carregar_dados(); registrar_no_servidor(dados, ctx.guild.id if ctx.guild else None, ctx.author.id)
        u = get_user(dados, ctx.author)
        if u["creditos"] <= 0:
            await ctx.send(f"{ctx.author.mention} Tu ta com **0 creditos**, nao pode jogar! 😢", delete_after=8); return
        if u["creditos"] < aposta:
            await ctx.send(f"{ctx.author.mention} Tu tem **{u['creditos']}**, nao da pra apostar **{aposta}**!", delete_after=8); return
        u["creditos"] -= aposta; salvar_dados(dados)
        animal = random.choice(ANIMAIS)
        rinha = {"canal_id": ctx.channel.id, "guild_id": ctx.guild.id if ctx.guild else None, "criador_id": ctx.author.id, "criador_mention": ctx.author.mention, "aposta": aposta, "jogadores": [{"id": ctx.author.id, "nome": ctx.author.display_name, "animal": animal}], "finalizada": False, "banner_msg": None}
        rinha_ativa[ctx.channel.id] = rinha
    view = RinhaView(ctx.channel.id)
    msg = await ctx.send(embed=embed_rinha(rinha), view=view)
    rinha["banner_msg"] = msg
    asyncio.create_task(auto_start_rinha(ctx.channel.id))
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CheckFailure): return
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("So ADM pode usar isso!", delete_after=5); return
    if isinstance(error, commands.BadArgument):
        await ctx.send("Argumento invalido! Ex: `!rinha 10`", delete_after=5); return
    raise error
keep_alive()
bot.run(TOKEN)
