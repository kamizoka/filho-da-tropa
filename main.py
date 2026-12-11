import discord
from discord.ext import commands
import os, random, asyncio, threading, json, base64, time, urllib.request, urllib.error, io, aiohttp, re, datetime
from flask import Flask
from dotenv import load_dotenv
from PIL import Image, ImageDraw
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
# PELES - só as que você mandou, nada inventado - 23 no total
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
# CAMISAS - só o que você mandou
ROUPAS_CAMISA={
    "Nenhum": None,
    "Regata Branca": "roupas/regata_branca.png",
    "Regata Laranja": "roupas/regata_laranja.png",
    "Regata Preta": "roupas/regata_preta.png",
    "Regata Menta": "roupas/regata_menta.png",
    "Polo Verde Listrado": "roupas/polo_verde.png",
    "Polo Roxo Listrado": "roupas/polo_roxo.png",
    "Polo Azul Listrado": "roupas/polo_azul.png",
    "Polo Suspensorio Mostarda": "roupas/polo_suspensorio_mostarda.png",
    "Polo Suspensorio Vermelho": "roupas/polo_suspensorio_vermelho.png",
    "Polo Suspensorio Azul": "roupas/polo_suspensorio_azul.png",
}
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
        a["criado_em"]=datetime.datetime.now().strftime("%d/%m/%Y")
        avs[str(uid)]=a; salvar(dados)
    return a
def montar_imagem(dados, cfg):
    W, H = 1000, 1000
    canvas = Image.new("RGBA", (W, H), (240, 240, 245, 255))
    d = ImageDraw.Draw(canvas)
    d.ellipse([250, 870, 750, 950], fill=(170, 170, 185, 255))
    base = None
    caminho_pele = PELES.get(cfg.get("pele", "Branco"), PELES["Branco"])
    try:
        if caminho_pele and os.path.exists(caminho_pele):
            base = Image.open(caminho_pele).convert("RGBA")
        elif caminho_pele:
            url = f"https://raw.githubusercontent.com/{GITHUB_REPO}/{GITHUB_BRANCH}/{caminho_pele}"
            with urllib.request.urlopen(url, timeout=10) as resp:
                base = Image.open(io.BytesIO(resp.read())).convert("RGBA")
    except Exception as e:
        print(f"Erro pele: {e}")
        base = None
    if base is None:
        base = Image.new("RGBA", (500, 800), (255,255,255,255))
    bw, bh = base.size
    nova_altura = 780
    nova_largura = int(bw * nova_altura / bh)
    base = base.resize((nova_largura, nova_altura), Image.LANCZOS)
    x = (W - nova_largura) // 2
    y = 80
    canvas.alpha_composite(base, (x, y))
    itens_codigo = get_itens(dados)
    for cat in ["cabelo","calca","camisa","acessorio","chapeu"]:
        nome = cfg.get(cat, "Nenhum")
        if nome and nome != "Nenhum":
            caminho = itens_codigo.get(cat, {}).get(nome)
            if caminho and isinstance(caminho, str) and caminho.startswith("roupas/"):
                try:
                    if os.path.exists(caminho):
                        camada_full = Image.open(caminho).convert("RGBA")
                    else:
                        url = f"https://raw.githubusercontent.com/{GITHUB_REPO}/{GITHUB_BRANCH}/{caminho}"
                        with urllib.request.urlopen(url, timeout=10) as resp:
                            camada_full = Image.open(io.BytesIO(resp.read())).convert("RGBA")
                    # A regata vem 1000x1000 com fundo transparente, mas na posição original dela
                    # O bot mesmo recorta só a regata e encaixa no corpo do cachorro
                    # Se a camada já for 1000x1000 e a regata já estiver no corpo, usa direto
                    # Senão, recorta pela transparência e coloca no torso
                    try:
                        import numpy as _np
                        _a = _np.array(camada_full)
                        _mask = _a[:,:,3] > 10
                        _ys, _xs = _np.where(_mask)
                        if len(_ys) > 0:
                            _x0, _x1, _y0, _y1 = _xs.min(), _xs.max(), _ys.min(), _ys.max()
                            _w, _h = _x1-_x0+1, _y1-_y0+1
                            # Se a regata já ocupa o canvas quase todo ou já tá no corpo, usa direto
                            # Senão, recorta e encaixa: largura 285, centro 495, topo 365
                            if _w < 900 and _h < 900:
                                _crop = camada_full.crop((_x0, _y0, _x1+1, _y1+1))
                                _tw = 285
                                _th = int(_crop.height * _tw / _crop.width)
                                _crop = _crop.resize((_tw, _th), Image.LANCZOS)
                                _px = 495 - _tw//2
                                _py = 365
                                canvas.alpha_composite(_crop, (_px, _py))
                            else:
                                canvas.alpha_composite(camada_full, (0, 0))
                        else:
                            canvas.alpha_composite(camada_full, (0, 0))
                    except Exception:
                        canvas.alpha_composite(camada_full, (0, 0))
                except Exception as e:
                    print(f"Erro camada {cat} {nome}: {e}")
    final = Image.new("RGB", canvas.size, (240,240,245))
    final.paste(canvas, mask=canvas.split()[3] if canvas.mode=="RGBA" else None)
    buf = io.BytesIO(); final.save(buf, format="PNG"); buf.seek(0)
    return buf
async def apagar_comando(ctx):
    try: await ctx.message.delete()
    except Exception: pass
class AvatarView(discord.ui.View):
    def __init__(self, user, painel_msg=None): super().__init__(timeout=300); self.user=user; self.painel_msg=painel_msg
    async def abrir_select(self, interaction, titulo, campo, opcoes):
        await interaction.response.defer(ephemeral=True)
        view = SelectView(self.user, campo, opcoes, painel_msg=self.painel_msg)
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
    @discord.ui.button(label="✅ SALVAR", style=discord.ButtonStyle.green)
    async def salvar_btn(self, interaction, button):
        await interaction.response.defer(ephemeral=True)
        dados=carregar(); get_avatar(dados, self.user.id, self.user.display_name); salvar(dados)
        await interaction.followup.send("✅ Cachorrinho salvo!", ephemeral=True)
class SelectView(discord.ui.View):
    def __init__(self, user, campo, opcoes, painel_msg=None):
        super().__init__(timeout=120); self.user=user; self.campo=campo; self.painel_msg=painel_msg
        sel = discord.ui.Select(placeholder=f"Escolhe - {campo}", options=[discord.SelectOption(label=o[:100]) for o in opcoes] if opcoes else [discord.SelectOption(label="Nenhum")])
        async def cb(interaction):
            if interaction.user.id != self.user.id:
                await interaction.response.send_message("Só você pode trocar!", ephemeral=True); return
            await interaction.response.defer(ephemeral=True)
            dados=carregar(); cfg=get_avatar(dados, self.user.id, self.user.display_name); cfg[self.campo]=sel.values[0]; salvar(dados)
            # EDITA O PAINEL PRINCIPAL EM TEMPO REAL
            try:
                buf2=montar_imagem(dados, cfg); arq2=discord.File(buf2, filename="cachorrinho.png")
                lista = f"Pele: {cfg.get('pele', 'Nenhum')}\nCabelo: {cfg.get('cabelo', 'Nenhum')}\nCamisa: {cfg.get('camisa', 'Nenhum')}\nCalça: {cfg.get('calca', 'Nenhum')}\nAcessório: {cfg.get('acessorio', 'Nenhum')}\nChapéu: {cfg.get('chapeu', 'Nenhum')}\nFundo: {cfg.get('fundo', 'Nenhum')}"
                emb2=discord.Embed(title=f"🐶 Cachorrinho de {self.user.display_name}", description=lista, color=0x000000)
                emb2.set_image(url="attachment://cachorrinho.png")
                painel = self.painel_msg
                if painel is not None:
                    nova_view = AvatarView(self.user, painel_msg=painel)
                    await painel.edit(embed=emb2, attachments=[arq2], view=nova_view)
            except Exception as e:
                print(f"[meuavatar] Erro editar painel: {e}")
            await interaction.followup.send(f"✅ Trocado! **{campo}: {sel.values[0]}** - Olha o painel que já atualizou!", ephemeral=True)
        sel.callback=cb; self.add_item(sel)
@bot.command(name="avatar")
async def avatar_cmd(ctx, member: discord.Member = None):
    await apagar_comando(ctx)
    alvo = member or ctx.author
    dados=carregar(); avs=dados.get("avatares",{})
    if str(alvo.id) not in avs:
        if member: await ctx.send(f"{alvo.display_name} ainda não criou! Manda ele dar `!meuavatar`", delete_after=8)
        else: await ctx.send("Você ainda não criou! Dá `!meuavatar` pra criar o seu!", delete_after=8)
        return
    cfg=avs[str(alvo.id)]
    partes = []
    for campo in ["pele", "cabelo", "cor_cabelo", "camisa", "calca", "acessorio", "chapeu"]:
        v = cfg.get(campo, "Nenhum")
        if v and v != "Nenhum":
            partes.append(v)
    info = ", ".join(partes) if partes else "Nenhum"
    criado = cfg.get("criado_em", "")
    desc = info
    if criado:
        desc += f"\nCriado em *{criado}*"
    buf=montar_imagem(dados, cfg); arq=discord.File(buf, filename="cachorrinho.png")
    emb=discord.Embed(title=f"Avatar de {alvo.display_name}", description=desc, color=0xFFFFFF)
    emb.set_image(url="attachment://cachorrinho.png")
    await ctx.send(embed=emb, file=arq)
@bot.command(name="meuavatar")
async def meuavatar(ctx):
    await apagar_comando(ctx)
    dados=carregar(); cfg=get_avatar(dados, ctx.author.id, ctx.author.display_name); salvar(dados)
    buf=montar_imagem(dados, cfg); arq=discord.File(buf, filename="cachorrinho.png")
    lista = f"Pele: {cfg.get('pele', 'Nenhum')}\nCabelo: {cfg.get('cabelo', 'Nenhum')}\nCamisa: {cfg.get('camisa', 'Nenhum')}\nCalça: {cfg.get('calca', 'Nenhum')}\nAcessório: {cfg.get('acessorio', 'Nenhum')}\nChapéu: {cfg.get('chapeu', 'Nenhum')}\nFundo: {cfg.get('fundo', 'Nenhum')}"
    emb=discord.Embed(title=f"🐶 Cachorrinho de {ctx.author.display_name}", description=lista, color=0x000000)
    emb.set_image(url="attachment://cachorrinho.png")
    # Manda UMA vez só - antes tava mandando e editando com o mesmo arquivo, aí a imagem sumia na primeira vez
    view = AvatarView(ctx.author)
    painel = await ctx.send(embed=emb, file=arq, view=view)
    # Agora que o painel existe, avisa a view qual é o painel pra ela editar em tempo real
    # SEM mandar de novo, SEM editar com o mesmo arquivo (que tava fazendo a imagem sumir)
    view.painel_msg = painel
@bot.command(name="ajuda")
async def ajuda(ctx):
    await apagar_comando(ctx)
    texto="**🐶 CACHORRINHO - COMANDOS**\n\n**!meuavatar** - Edita o SEU\n**!avatar** - Vê o SEU\n**!avatar @pessoa** - Vê o de alguém\n**!dl** - Baixa vídeo sem marca / imagem / print do site (responde a msg, ou !dl <link>, ou !dl @pessoa)\n**!ajuda** - Mostra isso aqui"
    await ctx.send(f"{ctx.author.mention} {texto}", delete_after=20)
@bot.command(name="backup")
@commands.has_permissions(administrator=True)
async def backup(ctx):
    await apagar_comando(ctx); salvar(carregar()); await ctx.send("✅ Backup feito!", delete_after=10)
@bot.tree.command(name="ajuda", description="Mostra os comandos, só pra você")
async def ajuda_slash(interaction: discord.Interaction):
    texto="**🐶 CACHORRINHO - COMANDOS**\n\n**!meuavatar** - Edita o SEU\n**!avatar** - Vê o SEU\n**!avatar @pessoa** - Vê o de alguém"
    await interaction.response.send_message(texto, ephemeral=True)
@bot.command(name="dl")
@commands.cooldown(1, 2, commands.BucketType.user)
async def dl_cmd(ctx, *, argumento: str = None):
    await apagar_comando(ctx)
    link_direto = None
    alvo_msg = None
    membro_marcado = None
    if argumento:
        argumento = argumento.strip()
        if argumento.startswith("http"):
            link_direto = argumento.split()[0]
        elif ctx.message.mentions:
            membro_marcado = ctx.message.mentions[0]
        elif argumento:
            for m in ctx.guild.members if ctx.guild else []:
                if argumento.lower() in m.display_name.lower() or argumento.lower() in m.name.lower():
                    membro_marcado = m
                    break
    if membro_marcado is not None:
        try:
            async for m in ctx.channel.history(limit=50, before=ctx.message):
                if m.author.id != membro_marcado.id:
                    continue
                if m.attachments or "http" in (m.content or ""):
                    alvo_msg = m
                    break
        except Exception:
            pass
        if alvo_msg is None:
            await ctx.send(f"Não achei nenhum link nem imagem de {membro_marcado.mention} lá em cima!", delete_after=10)
            return
    elif link_direto is None:
        if ctx.message.reference and ctx.message.reference.message_id:
            try:
                alvo_msg = await ctx.channel.fetch_message(ctx.message.reference.message_id)
            except Exception:
                alvo_msg = None
        if alvo_msg is None:
            try:
                async for m in ctx.channel.history(limit=5, before=ctx.message):
                    if m.author.id == bot.user.id:
                        continue
                    alvo_msg = m
                    break
            except Exception:
                alvo_msg = None
    if link_direto is None and alvo_msg is None:
        await ctx.send("Manda o `!dl` respondendo a mensagem com o link/imagem, ou manda ele logo depois dela!", delete_after=10)
        return
    if link_direto is not None:
        class _MsgFake:
            def __init__(self, txt):
                self.content = txt
                self.attachments = []
        alvo_msg = _MsgFake(link_direto)
    if alvo_msg.attachments:
        for att in alvo_msg.attachments:
            try:
                async with aiohttp.ClientSession() as s:
                    async with s.get(att.url) as r:
                        if r.status == 200:
                            dados = await r.read()
                            await ctx.send(file=discord.File(io.BytesIO(dados), filename=att.filename))
                            return
            except Exception as e:
                print(f"[dl] Erro anexo: {e}")
        await ctx.send("Não consegui baixar esse arquivo!", delete_after=10)
        return
    texto = alvo_msg.content or ""
    links = re.findall(r"https?://\S+", texto)
    if not links:
        await ctx.send("Não achei nenhum link nem imagem na mensagem de cima! Responde a mensagem com o link com `!dl`", delete_after=10)
        return
    url = links[0].strip("<>").rstrip(").,!")
    await ctx.send(f"Baixando... `{url[:80]}`", delete_after=5)
    dominio = url.lower()
    if any(dominio.split("?")[0].endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".gif", ".webp"]):
        try:
            async with aiohttp.ClientSession() as s:
                async with s.get(url, headers={"User-Agent": "Mozilla/5.0"}) as r:
                    if r.status == 200:
                        dados = await r.read()
                        nome = url.split("/")[-1].split("?")[0] or "imagem.png"
                        await ctx.send(file=discord.File(io.BytesIO(dados), filename=nome))
                        return
        except Exception as e:
            print(f"[dl] Erro imagem: {e}")
    eh_video = any(x in dominio for x in ["tiktok.com", "instagram.com", "youtube.com/shorts", "youtu.be", "twitter.com", "x.com", "facebook.com/reel", "fb.watch"])
    if eh_video:
        try:
            import subprocess, tempfile, glob
            with tempfile.TemporaryDirectory() as tmp:
                cmd = ["yt-dlp", "-f", "mp4/best", "--no-playlist", "-o", f"{tmp}/video.%(ext)s", "--max-filesize", "25M", url]
                proc = await asyncio.to_thread(subprocess.run, cmd, capture_output=True, text=True, timeout=60)
                arquivos = glob.glob(f"{tmp}/video.*")
                if arquivos:
                    await ctx.send(file=discord.File(arquivos[0], filename="video_sem_marca.mp4"))
                    return
        except Exception as e:
            print(f"[dl] Erro yt-dlp: {e}")
        await ctx.send("Não consegui baixar o vídeo sem marca d'água direto (o TikTok/Instagram bloqueia às vezes). Tenta de novo em uns minutos!")
    try:
        print_url = f"https://image.thum.io/get/width/1200/crop/800/noanimate/{url}"
        async with aiohttp.ClientSession() as s:
            async with s.get(print_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=aiohttp.ClientTimeout(total=30)) as r:
                if r.status == 200:
                    dados = await r.read()
                    await ctx.send(f"Print da tela inicial de: {url}", file=discord.File(io.BytesIO(dados), filename="print_site.png"))
                    return
    except Exception as e:
        print(f"[dl] Erro print: {e}")
    await ctx.send(f"Não consegui baixar isso! Link: {url}")
@bot.event
async def on_ready():
    print(f"Logado como {bot.user} - CACHORRINHO"); _gh_carregar_thread(ARQUIVO)
    try: await bot.tree.sync()
    except Exception: pass
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        segundos = int(error.retry_after)
        await ctx.send(f"Calma aí! Espera mais {segundos}s pra usar de novo! ⏳", delete_after=5)
        return
    if isinstance(error, commands.CheckFailure): return
    raise error
keep_alive()
bot.run(TOKEN)
