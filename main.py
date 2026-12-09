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
GITHUB_BRANCH = os.getenv("GITHUB_BRANCH", "principal")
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
# PELES - 23 no total, so as que tu mandou, nada inventado
PELES={
    "Nenhum": None,
    "Branco": "pele/pele_branco.png",
    "Azul Marinho": "pele/pele_azul_marinho.png",
    "Marrom": "pele/pele_marrom.png",
    "Laranja": "pele/pele_laranja.png",
    "Verde Limao": "pele/pele_verde_limao.png",
    "Caramelo": "pele/pele_caramelo.png",
    "Roxo": "pele/pele_roxo.png",
    "Lilas": "pele/pele_lilas.png",
    "Azul": "pele/pele_azul.png",
    "Azul Claro": "pele/pele_azul_claro.png",
    "Verde Escuro": "pele/pele_verde_escuro.png",
    "Verde": "pele/pele_verde.png",
    "Rosa Velho": "pele/pele_rosa_velho.png",
    "Vermelho": "pele/pele_vermelho.png",
    "Magenta": "pele/pele_magenta.png",
    "Lilas Claro": "pele/pele_lilas_claro.png",
    "Preto": "pele/pele_preto.png",
    "Cinza Escuro": "pele/pele_cinza_escuro.png",
    "Grafite": "pele/pele_grafite.png",
    "Marrom Claro": "pele/pele_marrom_claro.png",
    "Pessego": "pele/pele_pessego.png",
    "Creme": "pele/pele_creme.png",
    "Marfim": "pele/pele_marfim.png",
}
CORES_CABELO={"Nenhum": None}
FUNDOS={"Nenhum": None}
ROUPAS_CAMISA={"Nenhum": None}
ROUPAS_CALCA={"Nenhum": None}
ROUPAS_ACESSORIO={"Nenhum": None}
ROUPAS_CHAPEU={"Nenhum": None}
CABELOS={"Nenhum": None}
def get_itens(dados):
    return {"camisa": ROUPAS_CAMISA, "calca": ROUPAS_CALCA, "acessorio": ROUPAS_ACESSORIO, "chapeu": ROUPAS_CHAPEU, "cabelo": CABELOS}
def avatar_padrao(): return {"pele":"Branco","cabelo":"Nenhum","cor_cabelo":"Nenhum","camisa":"Nenhum","calca":"Nenhum","acessorio":"Nenhum","chapeu":"Nenhum","fundo":"Nenhum"}
def get_avatar(dados, uid, nome):
    avs=dados.setdefault("avatares",{}); a=avs.get(str(uid))
    if not a:
        a=avatar_padrao(); a["nome"]=nome
        import datetime
        a["criado_em"]=datetime.datetime.now().strftime("%d/%m/%Y")
        avs[str(uid)]=a; salvar(dados)
    # quem ja tinha avatar e nao tinha data, bota a de agora sem apagar nada
    if "criado_em" not in a:
        import datetime
        a["criado_em"]=datetime.datetime.now().strftime("%d/%m/%Y")
        avs[str(uid)]=a; salvar(dados)
    return a
def montar_imagem(dados, cfg):
    W, H = 1000, 1000
    canvas = Image.new("RGBA", (W, H), (240, 240, 245, 255))
    from PIL import ImageDraw
    d = ImageDraw.Draw(canvas)
    d.ellipse([250, 870, 750, 950], fill=(170, 170, 185, 255))
    pele = cfg.get("pele", "Branco")
    caminho_pele = PELES.get(pele)
    base = None
    try:
        if caminho_pele and isinstance(caminho_pele, str) and caminho_pele.startswith("pele/"):
            if os.path.exists(caminho_pele):
                base = Image.open(caminho_pele).convert("RGBA")
            else:
                url = f"https://raw.githubusercontent.com/{GITHUB_REPO}/{GITHUB_BRANCH}/{caminho_pele}"
                with urllib.request.urlopen(url, timeout=10) as resp:
                    base = Image.open(io.BytesIO(resp.read())).convert("RGBA")
        elif os.path.exists("cachorrinho_base.png"):
            base = Image.open("cachorrinho_base.png").convert("RGBA")
        else:
            url = f"https://raw.githubusercontent.com/{GITHUB_REPO}/{GITHUB_BRANCH}/cachorrinho_base.png"
            with urllib.request.urlopen(url, timeout=10) as resp:
                base = Image.open(io.BytesIO(resp.read())).convert("RGBA")
    except Exception as e:
        print(f"Erro base pele {pele} caminho {caminho_pele}: {e}")
        base = None
        try:
            import urllib.request as _ur
            url2 = f"https://raw.githubusercontent.com/{GITHUB_REPO}/{GITHUB_BRANCH}/{caminho_pele}"
            req2 = _ur.Request(url2, headers={"User-Agent": "Mozilla/5.0"})
            with _ur.urlopen(req2, timeout=15) as resp2:
                base = Image.open(io.BytesIO(resp2.read())).convert("RGBA")
        except Exception as e2:
            print(f"Retry falhou tambem: {e2}")
            base = Image.new("RGBA", (500, 800), (255,255,255,255))
    nova_largura = 345
    nova_altura = 780
    if base is not None:
        bw, bh = base.size
        nova_altura = 780
        nova_largura = int(bw * nova_altura / bh)
        base = base.resize((nova_largura, nova_altura), Image.LANCZOS)
        x = (W - nova_largura) // 2
        y = 80
        canvas.alpha_composite(base, (x, y))
    else:
        x = 327
        y = 80
    itens_codigo = get_itens(dados)
    for cat in ["cabelo","calca","camisa","acessorio","chapeu"]:
        nome = cfg.get(cat, "Nenhum")
        if nome and nome != "Nenhum":
            caminho = itens_codigo.get(cat, {}).get(nome)
            if caminho and isinstance(caminho, str) and caminho.startswith("roupas/"):
                try:
                    if os.path.exists(caminho):
                        camada = Image.open(caminho).convert("RGBA")
                    else:
                        url = f"https://raw.githubusercontent.com/{GITHUB_REPO}/{GITHUB_BRANCH}/{caminho}"
                        with urllib.request.urlopen(url, timeout=10) as resp:
                            camada = Image.open(io.BytesIO(resp.read())).convert("RGBA")
                    camada = camada.resize((nova_largura, nova_altura), Image.LANCZOS)
                    canvas.alpha_composite(camada, (x, y))
                except Exception as e:
                    print(f"Erro camada {cat} {nome}: {e}")
    final = Image.new("RGB", canvas.size, (240,240,245))
    final.paste(canvas, mask=canvas.split()[3] if canvas.mode=="RGBA" else None)
    buf = io.BytesIO(); final.save(buf, format="PNG"); buf.seek(0)
    return buf
def descricao(cfg):
    return f"🐶 **Pele:** {cfg.get('pele')}\n💇 **Cabelo:** {cfg.get('cabelo')} - {cfg.get('cor_cabelo')}\n👕 **Camisa:** {cfg.get('camisa')}\n👖 **Calca:** {cfg.get('calca')}\n🕶️ **Acessorio:** {cfg.get('acessorio')}\n🎩 **Chapeu:** {cfg.get('chapeu')}\n🌆 **Fundo:** {cfg.get('fundo')}"
async def apagar_comando(ctx):
    try: await ctx.message.delete()
    except Exception: pass
class AvatarView(discord.ui.View):
    def __init__(self, user): super().__init__(timeout=300); self.user=user; self.message=None
    async def abrir_select(self, interaction, titulo, campo, opcoes):
        await interaction.response.defer(ephemeral=True)
        view = SelectView(self.user, campo, opcoes, self.message, self)
        await interaction.followup.send(f"Escolhe **{titulo}**:", view=view, ephemeral=True)
    @discord.ui.button(label="🐶 Pele", style=discord.ButtonStyle.blurple)
    async def pele(self, interaction, button): await self.abrir_select(interaction, "Pele", "pele", list(PELES.keys()))
    @discord.ui.button(label="💇 Cabelo", style=discord.ButtonStyle.blurple)
    async def cabelo(self, interaction, button): await self.abrir_select(interaction, "Cabelo", "cabelo", list(CABELOS.keys()))
    @discord.ui.button(label="🎨 Cor do Cabelo", style=discord.ButtonStyle.blurple)
    async def cor_cabelo(self, interaction, button): await self.abrir_select(interaction, "Cor do Cabelo", "cor_cabelo", list(CORES_CABELO.keys()))
    @discord.ui.button(label="👕 Camisa", style=discord.ButtonStyle.green)
    async def camisa(self, interaction, button): await self.abrir_select(interaction, "Camisa", "camisa", list(ROUPAS_CAMISA.keys()))
    @discord.ui.button(label="👖 Calca", style=discord.ButtonStyle.green)
    async def calca(self, interaction, button): await self.abrir_select(interaction, "Calca", "calca", list(ROUPAS_CALCA.keys()))
    @discord.ui.button(label="🕶️ Acessorio", style=discord.ButtonStyle.gray)
    async def acc(self, interaction, button): await self.abrir_select(interaction, "Acessorio", "acessorio", list(ROUPAS_ACESSORIO.keys()))
    @discord.ui.button(label="🎩 Chapeu", style=discord.ButtonStyle.gray)
    async def chapeu(self, interaction, button): await self.abrir_select(interaction, "Chapeu", "chapeu", list(ROUPAS_CHAPEU.keys()))
    @discord.ui.button(label="🌆 Fundo", style=discord.ButtonStyle.gray)
    async def fundo(self, interaction, button): await self.abrir_select(interaction, "Fundo", "fundo", list(FUNDOS.keys()))
    # Botão Ver removido - agora cada troca já atualiza a mensagem original sozinha
    @discord.ui.button(label="✅ SALVAR", style=discord.ButtonStyle.green)
    async def salvar_btn(self, interaction, button):
        await interaction.response.defer(ephemeral=True)
        dados=carregar(); get_avatar(dados, self.user.id, self.user.display_name); salvar(dados)
        await interaction.followup.send("✅ Cachorrinho salvo!", ephemeral=True)
class SelectView(discord.ui.View):
    def __init__(self, user, campo, opcoes, mensagem_principal=None, pai=None):
        super().__init__(timeout=120); self.user=user; self.campo=campo; self.mensagem_principal=mensagem_principal; self.pai=pai
        sel = discord.ui.Select(placeholder=f"Escolhe - {campo}", options=[discord.SelectOption(label=o[:100]) for o in opcoes] if opcoes else [discord.SelectOption(label="Nenhum")])
        async def cb(interaction):
            if interaction.user.id != self.user.id:
                await interaction.response.send_message("Só você pode trocar!", ephemeral=True); return
            await interaction.response.defer(ephemeral=True)
            dados=carregar(); cfg=get_avatar(dados, self.user.id, self.user.display_name); cfg[self.campo]=sel.values[0]; salvar(dados)
            # Edita a mensagem original do !meuavatar com a foto nova e a listinha atualizada - sem spam
            try:
                if self.mensagem_principal is not None:
                    buf2=montar_imagem(dados, cfg); arq2=discord.File(buf2, filename="cachorrinho.png")
                    emb2=discord.Embed(title=f"🐶 Cachorrinho de {self.user.display_name}", description=descricao(cfg), color=0x000000)
                    emb2.set_image(url="attachment://cachorrinho.png")
                    await self.mensagem_principal.edit(embed=emb2, attachments=[arq2], view=self.pai)
            except Exception as e:
                print(f"Erro ao editar painel: {e}")
            await interaction.followup.send(f"✅ Trocado! **{campo}: {sel.values[0]}**", ephemeral=True)
        sel.callback=cb; self.add_item(sel)
@bot.command(name="avatar")
async def avatar_cmd(ctx, member: discord.Member = None):
    await apagar_comando(ctx)
    alvo = member or ctx.author
    dados=carregar(); avs=dados.get("avatares",{})
    if str(alvo.id) not in avs:
        if member: await ctx.send(f"{alvo.display_name} ainda nao criou! Manda ele dar `!meuavatar`", delete_after=8)
        else: await ctx.send("Você ainda não criou! Dá `!meuavatar` pra criar o seu!", delete_after=8)
        return
    cfg=avs[str(alvo.id)]
    # se avatar antigo nao tinha data, cria agora
    if "criado_em" not in cfg:
        import datetime
        cfg["criado_em"]=datetime.datetime.now().strftime("%d/%m/%Y"); salvar(dados)
    buf=montar_imagem(dados, cfg); arq=discord.File(buf, filename="cachorrinho.png")
    # Estilo NotSoBot do print - so o !avatar fica branco, o !meuavatar continua preto
    emb=discord.Embed(color=0xFFFFFF)
    emb.set_author(name=f"Avatar de {alvo.display_name}", icon_url=alvo.display_avatar.url if alvo.display_avatar else None)
    # infos bem discretas, tudo em cinza claro, sem gritar
    infos=[]
    if cfg.get("pele") and cfg.get("pele")!="Nenhum": infos.append(f"{cfg.get('pele')}")
    if cfg.get("cabelo") and cfg.get("cabelo")!="Nenhum": infos.append(f"{cfg.get('cabelo')}")
    if cfg.get("cor_cabelo") and cfg.get("cor_cabelo")!="Nenhum": infos.append(f"{cfg.get('cor_cabelo')}")
    if cfg.get("camisa") and cfg.get("camisa")!="Nenhum": infos.append(f"{cfg.get('camisa')}")
    if cfg.get("calca") and cfg.get("calca")!="Nenhum": infos.append(f"{cfg.get('calca')}")
    if cfg.get("acessorio") and cfg.get("acessorio")!="Nenhum": infos.append(f"{cfg.get('acessorio')}")
    if cfg.get("chapeu") and cfg.get("chapeu")!="Nenhum": infos.append(f"{cfg.get('chapeu')}")
    if cfg.get("fundo") and cfg.get("fundo")!="Nenhum": infos.append(f"{cfg.get('fundo')}")
    if not infos: infos.append("Nenhum")
    emb.description=", ".join(infos) + f"\nCriado em *{cfg.get('criado_em','—')}*"
    emb.set_image(url="attachment://cachorrinho.png")
    emb.set_footer(text=f"Pedido por @{ctx.author.display_name}", icon_url=ctx.author.display_avatar.url if ctx.author.display_avatar else None)
    await ctx.send(embed=emb, file=arq)
@bot.command(name="meuavatar")
async def meuavatar(ctx):
    await apagar_comando(ctx)
    dados=carregar(); cfg=get_avatar(dados, ctx.author.id, ctx.author.display_name); salvar(dados)
    buf=montar_imagem(dados, cfg); arq=discord.File(buf, filename="cachorrinho.png")
    emb=discord.Embed(title=f"🐶 Cachorrinho de {ctx.author.display_name}", description=descricao(cfg), color=0x000000)
    emb.set_image(url="attachment://cachorrinho.png")
    view_panel = AvatarView(ctx.author)
    msg_panel = await ctx.send(embed=emb, file=arq, view=view_panel)
    view_panel.message = msg_panel
@bot.command(name="roupas")
async def roupas(ctx):
    await apagar_comando(ctx)
    texto=f"**🐶 PELE (23):** {', '.join([k for k in PELES.keys() if k!='Nenhum'])}\n**👕 CAMISA:** {', '.join([k for k in ROUPAS_CAMISA.keys() if k!='Nenhum']) or 'nenhuma ainda'}"
    await ctx.send(f"👕 **O QUE JA TEM NO BOT**\n\n{texto}", delete_after=20)
@bot.command(name="ajuda")
async def ajuda(ctx):
    await apagar_comando(ctx)
    texto="**🐶 CACHORRINHO - COMANDOS**\n\n**!meuavatar** - Edita o SEU\n**!avatar** - Ve o SEU\n**!avatar @pessoa** - Vê o de alguém\n**!roupas** - Ve o que ja tem\n**!ajuda** - Mostra isso aqui"
    await ctx.send(f"{ctx.author.mention} {texto}", delete_after=20)
@bot.command(name="backup")
@commands.has_permissions(administrator=True)
async def backup(ctx):
    await apagar_comando(ctx); salvar(carregar()); await ctx.send("✅ Backup feito!", delete_after=10)
@bot.tree.command(name="ajuda", description="Mostra os comandos, so pra ti")
async def ajuda_slash(interaction: discord.Interaction):
    texto="**🐶 CACHORRINHO - COMANDOS**\n\n**!meuavatar** - Edita o SEU\n**!avatar** - Ve o SEU\n**!avatar @pessoa** - Vê o de alguém"
    await interaction.response.send_message(texto, ephemeral=True)
@bot.event
async def on_ready():
    print(f"Logado como {bot.user} - CACHORRINHO"); _gh_carregar_thread(ARQUIVO)
    try: await bot.tree.sync()
    except Exception: pass
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CheckFailure): return
    raise error
keep_alive()
bot.run(TOKEN)