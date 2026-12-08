import discord
from discord.ext import commands
import os, random, asyncio, threading, json, base64, time, urllib.request, urllib.error, io, aiohttp
from flask import Flask
from dotenv import load_dotenv
from PIL import Image
load_dotenv()
TOKEN = os.getenv("TOKEN")
app = Flask(__name__)
@app.route("/")
def home(): return "CACHORRINHO BOT ON"
def rodar_site():
    port = int(os.environ.get("PORT", 10000)); app.run(host="0.0.0.0", port=port)
def keep_alive(): threading.Thread(target=rodar_site, daemon=True).start()
intents = discord.Intents.default(); intents.members=True; intents.message_content=True; intents.guilds=True
bot = commands.Bot(command_prefix="!", intents=intents)
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GITHUB_REPO = os.getenv("GITHUB_REPO", "Kamizoka/filho-da-tropa")
GITHUB_BRANCH = os.getenv("GITHUB_BRANCH", "main")
_CACHE={}; _CACHE_TEMPO={}
def _gh_headers():
    h={"Accept":"application/vnd.github+json","User-Agent":"Cachorrinho-Bot"}
    if GITHUB_TOKEN: h["Authorization"]=f"Bearer {GITHUB_TOKEN}"
    return h
def _gh_ler(arquivo):
    if not GITHUB_TOKEN or not GITHUB_REPO: return None
    url=f"https://api.github.com/repos/{GITHUB_REPO}/contents/{arquivo}?ref={GITHUB_BRANCH}"
    req=urllib.request.Request(url, headers=_gh_headers(), method="GET")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            d=json.loads(r.read().decode("utf-8")); c=d.get("content","")
            if not c: return {}
            t=base64.b64decode(c).decode("utf-8"); return json.loads(t) if t.strip() else {}
    except Exception: return None
def _gh_sha(arquivo):
    if not GITHUB_TOKEN or not GITHUB_REPO: return None
    url=f"https://api.github.com/repos/{GITHUB_REPO}/contents/{arquivo}?ref={GITHUB_BRANCH}"
    req=urllib.request.Request(url, headers=_gh_headers(), method="GET")
    try:
        with urllib.request.urlopen(req, timeout=10) as r: return json.loads(r.read().decode("utf-8")).get("sha")
    except Exception: return None
def _gh_salvar(arquivo, dados):
    if not GITHUB_TOKEN or not GITHUB_REPO: return False
    txt=json.dumps(dados, ensure_ascii=False, indent=2); b64=base64.b64encode(txt.encode("utf-8")).decode("utf-8")
    sha=_gh_sha(arquivo); payload={"message":f"Atualiza {arquivo} - cachorrinho - nao apagar","content":b64,"branch":GITHUB_BRANCH}
    if sha: payload["sha"]=sha
    url=f"https://api.github.com/repos/{GITHUB_REPO}/contents/{arquivo}"
    req=urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={**_gh_headers(),"Content-Type":"application/json"}, method="PUT")
    try:
        with urllib.request.urlopen(req, timeout=15) as r: print(f"[GitHub] Salvo {arquivo} {r.status}"); return True
    except Exception as e: print(f"[GitHub] Erro {arquivo}: {e}"); return False
def _gh_salvar_binario(arquivo, bytes_data):
    if not GITHUB_TOKEN or not GITHUB_REPO: return False
    b64=base64.b64encode(bytes_data).decode("utf-8"); sha=_gh_sha(arquivo)
    payload={"message":f"Adiciona {arquivo} - roupinha","content":b64,"branch":GITHUB_BRANCH}
    if sha: payload["sha"]=sha
    url=f"https://api.github.com/repos/{GITHUB_REPO}/contents/{arquivo}"
    req=urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={**_gh_headers(),"Content-Type":"application/json"}, method="PUT")
    try:
        with urllib.request.urlopen(req, timeout=20) as r: print(f"[GitHub] Binario {arquivo} {r.status}"); return True
    except Exception as e: print(f"[GitHub] Erro binario {arquivo}: {e}"); return False
def _gh_salvar_thread(arquivo, dados):
    copia=json.loads(json.dumps(dados, ensure_ascii=False)); threading.Thread(target=_gh_salvar, args=(arquivo,copia), daemon=True).start()
def _gh_carregar_thread(arquivo):
    def _c():
        d=_gh_ler(arquivo)
        if d is not None:
            _CACHE[arquivo]=d
            try:
                with open(arquivo,"w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=2)
            except Exception: pass
    threading.Thread(target=_c, daemon=True).start()
def carregar_json(arquivo):
    if arquivo in _CACHE: return json.loads(json.dumps(_CACHE[arquivo], ensure_ascii=False))
    try:
        with open(arquivo,"r",encoding="utf-8") as f: d=json.load(f); _CACHE[arquivo]=d; _gh_carregar_thread(arquivo); return d
    except Exception: pass
    d=_gh_ler(arquivo)
    if d is not None:
        _CACHE[arquivo]=d
        try:
            with open(arquivo,"w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=2)
        except Exception: pass
        return json.loads(json.dumps(d, ensure_ascii=False))
    return {}
def salvar_json(arquivo, dados):
    _CACHE[arquivo]=json.loads(json.dumps(dados, ensure_ascii=False))
    try:
        with open(arquivo,"w",encoding="utf-8") as f: json.dump(dados,f,ensure_ascii=False,indent=2)
    except Exception as e: print(f"Erro salvar {arquivo}: {e}")
    agora=time.time(); ultimo=_CACHE_TEMPO.get(arquivo,0)
    if agora-ultimo>=5: _CACHE_TEMPO[arquivo]=agora; _gh_salvar_thread(arquivo,dados)
    else:
        def _dep(): time.sleep(6); _gh_salvar(arquivo,dados)
        threading.Thread(target=_dep, daemon=True).start()
ARQUIVO="cachorrinho.json"
def carregar(): return carregar_json(ARQUIVO)
def salvar(d): salvar_json(ARQUIVO,d)
# ============================================================
# 👕👗 AQUI QUE TU ADICIONA AS ROUPAS DIRETO NO BOT 👕👗
# Como adicionar uma roupa nova:
# 1. Desenha a roupa em PNG transparente, mesmo tamanho da base (882x1913)
# 2. Sobe o PNG no GitHub dentro da pasta roupas/ ex: roupas/camisa_preta.png
# 3. Adiciona uma linha aqui embaixo, ex: "Camisa Preta": "roupas/camisa_preta.png",
# 4. Sobe o main.py de novo - pronto, ja aparece no !meuavatar pra todo mundo!
# ============================================================
CATEGORIAS=["pele","cabelo","cor_cabelo","camisa","calca","acessorio","chapeu","fundo"]
# --- ROUPAS QUE TU ADICIONOU ---
ROUPAS_CAMISA = {
    # "Nome que aparece no bot": "caminho do arquivo no GitHub",
    "Nenhum": None,
    # EXEMPLO - quando tu criar, descomenta e troca o nome:
    # "Camisa Preta": "roupas/camisa_preta.png",
    # "Moletom Rosa": "roupas/moletom_rosa.png",
    # "Vestido Vermelho": "roupas/vestido_vermelho.png",
}
ROUPAS_CALCA = {
    "Nenhum": None,
    # "Calca Jeans": "roupas/calca_jeans.png",
    # "Short Rosa": "roupas/short_rosa.png",
}
ROUPAS_ACESSORIO = {
    "Nenhum": None,
    # "Oculos de Sol": "roupas/oculos_sol.png",
    # "Corrente": "roupas/corrente.png",
    # "Brinco": "roupas/brinco.png",
}
ROUPAS_CHAPEU = {
    "Nenhum": None,
    # "Bone Preto": "roupas/bone_preto.png",
    # "Chapeu de Palha": "roupas/chapeu_palha.png",
}
# --- CABELO - tu tambem adiciona aqui se quiser cabelo desenhado ---
CABELOS = {
    "Nenhum": None,
    "Curto": None,  # cabelo desenhado pelo bot (sem PNG)
    "Longo": None,
    "Moicano": None,
    "Cacheado": None,
    "Coque": None,
    "Topete": None,
    # "Cabelo Rosa Longo": "roupas/cabelo_rosa_longo.png",  # se tu desenhar um cabelo, coloca aqui
}
PELES={"Branca":"#FFFFFF","Caramelo":"#D9A679","Marrom":"#8D5524","Preta":"#2B2B2B","Rosa":"#FFB6C1","Cinza":"#9E9E9E"}
CORES_CABELO={"Preto":"#1A1A1A","Castanho":"#5A3A1A","Loiro":"#F2C94C","Ruivo":"#C0392B","Rosa":"#FF6EB4","Azul":"#3498DB","Verde":"#2ECC71","Branco":"#EDEDED","Roxo":"#9B59B6"}
FUNDOS={"Branco":"#FFFFFF","Roxo":"#8E44AD","Azul":"#3498DB","Preto":"#111111","Rosa":"#FF6EB4","Verde":"#27AE60","Praia":"#5DADE2"}
def avatar_padrao(): return {"pele":"Branca","cabelo":"Nenhum","cor_cabelo":"Preto","camisa":"Nenhum","calca":"Nenhum","acessorio":"Nenhum","chapeu":"Nenhum","fundo":"Branco"}
def get_avatar(dados, uid, nome):
    avs=dados.setdefault("avatares",{}); a=avs.get(str(uid))
    if not a: a=avatar_padrao(); a["nome"]=nome; avs[str(uid)]=a; salvar(dados)
    return a
def get_itens(dados):
    # As roupas agora sao fixas no bot, tu adiciona no codigo - nao pelo Discord
    # O banco so guarda o que cada pessoa escolheu, nao as roupas
    return {"camisa": ROUPAS_CAMISA, "calca": ROUPAS_CALCA, "acessorio": ROUPAS_ACESSORIO, "chapeu": ROUPAS_CHAPEU, "cabelo": CABELOS}

# ---------- DESENHAR O CACHORRINHO COM AS ROUPAS ----------
async def baixar_imagem(url):
    async with aiohttp.ClientSession() as s:
        async with s.get(url) as r:
            if r.status != 200: return None
            return await r.read()
def montar_imagem(dados, cfg):
    # Fundo
    cor_fundo = FUNDOS.get(cfg.get("fundo","Branco"), "#FFFFFF")
    W,H = 882, 1913
    # tenta pegar a base local, se nao tiver baixa do GitHub
    base = None
    try:
        if os.path.exists("cachorrinho_base.png"):
            base = Image.open("cachorrinho_base.png").convert("RGBA")
        else:
            # baixa do repo
            import urllib.request as ur
            url = f"https://raw.githubusercontent.com/{GITHUB_REPO}/{GITHUB_BRANCH}/cachorrinho_base.png"
            with ur.urlopen(url, timeout=10) as resp:
                base = Image.open(io.BytesIO(resp.read())).convert("RGBA")
    except Exception as e:
        print("Erro base:", e)
        base = Image.new("RGBA", (W,H), (255,255,255,0))
    base = base.resize((W,H))
    # Fundo colorido
    canvas = Image.new("RGBA", (W,H), cor_fundo + "FF" if len(cor_fundo)==7 else cor_fundo)
    # Cor do cachorro: se nao for branco, tinta o branco do cachorro
    cor_pelo = PELES.get(cfg.get("cor","Branco"), "#FFFFFF")
    if cor_pelo != "#FFFFFF":
        # Cria versao colorida: onde era branco transparente, mantem; onde era traco preto, mantem preto
        # Como a base ja e so traco preto transparente, a gente coloca um fundo de pelo atras do traco
        # Simples: cria uma camada com a silhueta - por enquanto so muda o fundo do corpo usando o proprio traco como mascara
        # Pra nao complicar, vamos so colar a base por cima do fundo colorido - a cor fica no fundo mesmo
        pass
    canvas.alpha_composite(base)
    # Roupas por cima - cada roupa e um PNG transparente do mesmo tamanho 882x1913
    itens = dados.get("itens", {})
    for cat in ["cabelo","calca","camisa","acessorio","chapeu"]:
        nome = cfg.get(cat, "Nenhum")
        if nome and nome != "Nenhum":
            caminho = itens.get(cat, {}).get(nome)
            if caminho:
                try:
                    if os.path.exists(caminho):
                        camada = Image.open(caminho).convert("RGBA").resize((W,H))
                    else:
                        url = f"https://raw.githubusercontent.com/{GITHUB_REPO}/{GITHUB_BRANCH}/{caminho}"
                        import urllib.request as ur2
                        with ur2.urlopen(url, timeout=10) as resp:
                            camada = Image.open(io.BytesIO(resp.read())).convert("RGBA").resize((W,H))
                    canvas.alpha_composite(camada)
                except Exception as e:
                    print(f"Erro camada {cat} {nome}: {e}")
    # Reduz pra Discord nao pesar
    canvas.thumbnail((500, 1100))
    buf = io.BytesIO(); canvas.save(buf, format="PNG"); buf.seek(0)
    return buf
def descricao(cfg):
    return f"🐶 **Pele:** {cfg.get('pele')}\n💇 **Cabelo:** {cfg.get('cabelo')} - {cfg.get('cor_cabelo')}\n👕 **Camisa:** {cfg.get('camisa')}\n👖 **Calca:** {cfg.get('calca')}\n🕶️ **Acessorio:** {cfg.get('acessorio')}\n🎩 **Chapeu:** {cfg.get('chapeu')}\n🌆 **Fundo:** {cfg.get('fundo')}"
async def apagar_comando(ctx):
    try: await ctx.message.delete()
    except Exception: pass
class AvatarView(discord.ui.View):
    def __init__(self, user): super().__init__(timeout=300); self.user=user
    async def abrir_select(self, interaction, titulo, campo, opcoes):
        await interaction.response.defer(ephemeral=True)
        view = SelectView(self.user, campo, opcoes)
        await interaction.followup.send(f"Escolhe **{titulo}**:", view=view, ephemeral=True)
    @discord.ui.button(label="🐶 Pele", style=discord.ButtonStyle.blurple)
    async def pele(self, interaction, button): await self.abrir_select(interaction, "Pele", "pele", list(PELES.keys()))
    @discord.ui.button(label="💇 Cabelo", style=discord.ButtonStyle.blurple)
    async def cabelo(self, interaction, button):
        dados=carregar(); itens=get_itens(dados); await self.abrir_select(interaction, "Cabelo", "cabelo", list(itens.get("cabelo",{}).keys()))
    @discord.ui.button(label="🎨 Cor do Cabelo", style=discord.ButtonStyle.blurple)
    async def cor_cabelo(self, interaction, button): await self.abrir_select(interaction, "Cor do Cabelo", "cor_cabelo", list(CORES_CABELO.keys()))
    @discord.ui.button(label="👕 Camisa", style=discord.ButtonStyle.green)
    async def camisa(self, interaction, button):
        dados=carregar(); itens=get_itens(dados); opcoes=list(itens.get("camisa",{}).keys())
        await self.abrir_select(interaction, "Camisa", "camisa", opcoes)
    @discord.ui.button(label="👖 Calca", style=discord.ButtonStyle.green)
    async def calca(self, interaction, button):
        dados=carregar(); itens=get_itens(dados); opcoes=list(itens.get("calca",{}).keys())
        await self.abrir_select(interaction, "Calca", "calca", opcoes)
    @discord.ui.button(label="🕶️ Acessorio", style=discord.ButtonStyle.gray)
    async def acc(self, interaction, button):
        dados=carregar(); itens=get_itens(dados); opcoes=list(itens.get("acessorio",{}).keys())
        await self.abrir_select(interaction, "Acessorio", "acessorio", opcoes)
    @discord.ui.button(label="🎩 Chapeu", style=discord.ButtonStyle.gray)
    async def chapeu(self, interaction, button):
        dados=carregar(); itens=get_itens(dados); opcoes=list(itens.get("chapeu",{}).keys())
        await self.abrir_select(interaction, "Chapeu", "chapeu", opcoes)
    @discord.ui.button(label="🌆 Fundo", style=discord.ButtonStyle.gray)
    async def fundo(self, interaction, button): await self.abrir_select(interaction, "Fundo", "fundo", list(FUNDOS.keys()))
    @discord.ui.button(label="👀 Ver meu cachorrinho", style=discord.ButtonStyle.red)
    async def ver(self, interaction, button):
        await interaction.response.defer(ephemeral=True)
        dados=carregar(); cfg=get_avatar(dados, self.user.id, self.user.display_name)
        buf=montar_imagem(dados, cfg); arq=discord.File(buf, filename="cachorrinho.png")
        emb=discord.Embed(title=f"🐶 CACHORRINHO DE {self.user.display_name.upper()}", description=descricao(cfg), color=0xFF6EB4); emb.set_image(url="attachment://cachorrinho.png")
        await interaction.followup.send(embed=emb, file=arq, ephemeral=True)
    @discord.ui.button(label="✅ SALVAR", style=discord.ButtonStyle.green)
    async def salvar_btn(self, interaction, button):
        await interaction.response.defer(ephemeral=True)
        dados=carregar(); get_avatar(dados, self.user.id, self.user.display_name); salvar(dados)
        await interaction.followup.send("✅ Cachorrinho salvo!", ephemeral=True)
class SelectView(discord.ui.View):
    def __init__(self, user, campo, opcoes):
        super().__init__(timeout=120); self.user=user; self.campo=campo
        sel = discord.ui.Select(placeholder=f'Escolhe - {campo}', options=[discord.SelectOption(label=o[:100]) for o in opcoes] if opcoes else [discord.SelectOption(label='Nenhum')])
        async def cb(interaction):
            if interaction.user.id != self.user.id:
                await interaction.response.send_message('So o dono pode trocar!', ephemeral=True); return
            await interaction.response.defer(ephemeral=True)
            dados=carregar(); cfg=get_avatar(dados, self.user.id, self.user.display_name); cfg[self.campo]=sel.values[0]; salvar(dados)
            await interaction.followup.send(f'✅ Trocado! **{campo}: {sel.values[0]}** - Clica em 👀 Ver meu cachorrinho pra ver como ficou!', ephemeral=True)
        sel.callback=cb; self.add_item(sel)

@bot.command(name="avatar")
async def avatar_cmd(ctx, member: discord.Member = None):
    # !avatar = SO VE - sem editar
    # !avatar = ve o teu, !avatar @pessoa = ve o de alguem
    await apagar_comando(ctx)
    alvo = member or ctx.author
    dados=carregar(); avs=dados.get("avatares",{})
    if str(alvo.id) not in avs:
        if member:
            await ctx.send(f"{alvo.display_name} ainda nao criou! Manda ele dar `!meuavatar`", delete_after=8)
        else:
            await ctx.send(f"Tu ainda nao criou! Da `!meuavatar` pra criar o teu!", delete_after=8)
        return
    cfg=avs[str(alvo.id)]; buf=montar_imagem(dados, cfg); arq=discord.File(buf, filename="cachorrinho.png")
    emb=discord.Embed(title=f"🐶 CACHORRINHO DE {alvo.display_name.upper()}", description=descricao(cfg), color=0xFF6EB4); emb.set_image(url="attachment://cachorrinho.png")
    await ctx.send(embed=emb, file=arq)
@bot.command(name="meuavatar")
async def meuavatar(ctx):
    # !meuavatar = EDITA o teu avatar - aqui que aparecem as opcoes
    await apagar_comando(ctx)
    dados=carregar(); cfg=get_avatar(dados, ctx.author.id, ctx.author.display_name); salvar(dados)
    buf=montar_imagem(dados, cfg); arq=discord.File(buf, filename="cachorrinho.png")
    emb=discord.Embed(title=f"🐶 EDITAR MEU CACHORRINHO - {ctx.author.display_name.upper()}", description=descricao(cfg)+"\n\nClica nos botoes pra trocar!\nPele, cabelo, cor do cabelo, camisa, calca, acessorio, chapeu, fundo.\nAs roupas sao as que eu adicionei direto no bot.\nDepois clica em 👀 pra ver como ficou e ✅ pra salvar.", color=0xFF6EB4)
    emb.set_image(url="attachment://cachorrinho.png")
    await ctx.send(embed=emb, file=arq, view=AvatarView(ctx.author))
@bot.command(name="roupas")
async def roupas(ctx):
    await apagar_comando(ctx)
    dados=carregar(); itens=get_itens(dados)
    texto=""
    for cat, titulo in [("camisa","👕 CAMISA"),("calca","👖 CALCA"),("acessorio","🕶️ ACESSORIO"),("chapeu","🎩 CHAPEU"),("cabelo","💇 CABELO")]:
        lista=[k for k,v in itens.get(cat,{}).items() if k!="Nenhum"]
        texto+=f"**{titulo}:** {', '.join(lista) if lista else 'nenhuma ainda - tu adiciona direto no codigo do bot'}\n"
    texto+="\n**Pele:** "+", ".join(PELES.keys())+"\n**Cor do cabelo:** "+", ".join(CORES_CABELO.keys())
    # !roupas tambem e so pra quem deu - some depois
    await ctx.send(f"👕 **ROUPINHAS NO BOT**\n\n{texto}", delete_after=20)
@bot.command(name="ajuda")
async def ajuda(ctx):
    # !ajuda = aparece no servidor mas SO PRA QUEM DEU - some depois (efemera no chat)
    await apagar_comando(ctx)
    texto="**🐶 CACHORRINHO - COMANDOS**\n\n**!meuavatar** - Edita o TEU cachorrinho (pele, cabelo, cor do cabelo, camisa, calca, acessorio, chapeu, fundo)\n**!avatar** - Ve o TEU cachorrinho\n**!avatar @pessoa** - Ve o cachorrinho de alguem\n**!roupas** - Ve as roupinhas que ja tem no bot\n**!ajuda** - Mostra isso aqui, so pra ti\n\nAs roupas eu adiciono direto no codigo do bot, ai ja aparece no !meuavatar pra todo mundo escolher."
    # Manda e apaga em 20s - assim so quem deu ve, nao fica poluindo o chat
    await ctx.send(f"{ctx.author.mention} {texto}", delete_after=20)
@bot.command(name="backup")

@commands.has_permissions(administrator=True)
async def backup(ctx):
    await apagar_comando(ctx); salvar(carregar()); await ctx.send("✅ Backup feito!", delete_after=10)
@bot.event
async def on_ready():
    print(f"Logado como {bot.user} - CACHORRINHO"); _gh_carregar_thread(ARQUIVO)
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CheckFailure): return
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("Faltou argumento! Da `!ajuda`", delete_after=5); return
    raise error
@bot.tree.command(name="ajuda", description="Mostra os comandos, so pra ti")
async def ajuda_slash(interaction: discord.Interaction):
    texto="**🐶 CACHORRINHO - COMANDOS**\n\n**!meuavatar** - Edita o TEU cachorrinho\n**!avatar** - Ve o TEU\n**!avatar @pessoa** - Ve o de alguem\n**!roupas** - Ve as roupinhas\n**!ajuda** - Mostra isso aqui"
    await interaction.response.send_message(texto, ephemeral=True)
@bot.event
async def on_ready():
    print(f"Logado como {bot.user} - CACHORRINHO"); _gh_carregar_thread(ARQUIVO)
    try: await bot.tree.sync()
    except Exception: pass
keep_alive()
bot.run(TOKEN)