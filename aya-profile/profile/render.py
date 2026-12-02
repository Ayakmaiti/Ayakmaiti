#!/usr/bin/env python3
"""Render Aya Kmaiti's animated GitHub profile cards (SVG only; no JavaScript)."""
from __future__ import annotations
import base64, html, json, math, os, re, sys, urllib.request, urllib.error
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "profile"
CARDS = PROFILE / "cards"
ICONS_FILE = PROFILE / "icons.json"
USERNAME = "Ayakmaiti"
API = "https://api.github.com/graphql"
REST = "https://api.github.com"
STATIC = os.getenv("STATIC", "0") == "1"
TOKEN = os.getenv("PROFILE_TOKEN") or os.getenv("GITHUB_TOKEN")

# Keep this list as the single source of truth. Add/remove a tool here; ring layout recalculates.
TOOLS = [
    ("IA & Données", ["Python", "Jupyter", "Redis", "MySQL", "Git"]),
    ("Cloud & DevOps", ["Docker", "Kubernetes", "AWS", "Zabbix", "Git"]),
    ("Développement", ["Java", "Spring Boot", "Angular", "React", "Vite"]),
]
PALETTE = {"bg":"#0F1012","border":"#26292E","text":"#F3EEE6","muted":"#A29C94","orange":"#FF8A3D","butter":"#FFD45C","sage":"#8FD694","blush":"#FF9EB1","heat":["#1C1E22","#2E4429","#4C7A38","#8FD694","#FFD45C","#FF8A3D"]}

# Replace only the values marked À COMPLÉTER before publishing.
PROFILE_INFO = {
    "name":"Aya Kmaiti", "username":USERNAME,
    "school":"Université Mundiapolis · Cycle ingénieur Data Science & IA",
    "school_years":"ANNÉE DE DÉBUT–ANNÉE DE FIN · À COMPLÉTER",
    "location":"Casablanca, Maroc",
    "learning":"MLOps · Kubernetes · tests automatisés",
    "availability":"disponible pour un stage",
    "looking":"Stage / alternance en [DOMAINE] à partir de [DATE]",
    "email":"", "linkedin":"", "kaggle":"", "huggingface":"", "dockerhub":"", "portfolio":"",
    "preferred_tool":"[OUTIL PRÉFÉRÉ] — [UNE PHRASE QUI TE RESSEMBLE]",
}
PROJECTS = [
    {"name":"iris-docker-redis_tp4","color":"#FF8A3D","desc":"API de classification Iris conteneurisée : images Docker optimisées, scan Trivy et compteur de prédictions persistant dans Redis.","lang":"Python","tech":["Docker","Redis"],"url":"https://github.com/Ayakmaiti/iris-docker-redis_tp4"},
    {"name":"StudyMate-AI-chatbot","color":"#FF9EB1","desc":"Interface d'un assistant pédagogique en français : conversations multiples, rendu Markdown et reprise automatique.","lang":"JavaScript","tech":["React","Vite"],"url":"https://github.com/Ayakmaiti/StudyMate-AI-chatbot"},
    {"name":"Ebank-spring-security-angular","color":"#8FD694","desc":"Application bancaire : API REST sécurisée OAuth2/JWT, comptes, virements et interface d'administration Angular.","lang":"Java","tech":["Spring Boot","Angular","MySQL"],"url":"https://github.com/Ayakmaiti/Ebank-spring-security-angular"},
    {"name":"Spring-MVC-avec-Thymeleaf","color":"#FFD45C","desc":"Gestion de produits avec authentification, validation de formulaires et pages protégées.","lang":"Java","tech":["Spring MVC","Thymeleaf","MySQL"],"url":"https://github.com/Ayakmaiti/Spring-MVC-avec-Thymeleaf"},
]

# ---------- Utilities ----------
def esc(s): return html.escape(str(s), quote=True)
def req(url, headers=None, data=None, timeout=5):
    h={"User-Agent":"Ayakmaiti-profile-cards/1.0","Accept":"application/vnd.github+json"}; h.update(headers or {})
    r=urllib.request.Request(url, data=data, headers=h, method="POST" if data else "GET")
    with urllib.request.urlopen(r, timeout=timeout) as x: return x.read()
def svg_start(w=1280,h=360,title="Carte de profil"):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><defs>
    <linearGradient id="bg" x2="1" y2="1"><stop stop-color="#15171A"/><stop offset="1" stop-color="#0F1012"/></linearGradient>
    <linearGradient id="warm"><stop stop-color="#FF8A3D"/><stop offset=".52" stop-color="#FFD45C"/><stop offset="1" stop-color="#8FD694"/></linearGradient>
    <linearGradient id="cream" x2="0" y2="1"><stop stop-color="#fffdf8"/><stop offset=".52" stop-color="#DED5C8"/><stop offset="1" stop-color="#A99F91"/></linearGradient>
    <linearGradient id="orange" x2="1" y2="1"><stop stop-color="#FFB36D"/><stop offset="1" stop-color="#E86C28"/></linearGradient>
    <linearGradient id="sage" x2="1" y2="1"><stop stop-color="#B5E8B5"/><stop offset="1" stop-color="#579D69"/></linearGradient>
    <filter id="shadow" x="-30%" y="-30%" width="160%" height="180%"><feGaussianBlur stdDeviation="7"/></filter>
    <filter id="glow"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <clipPath id="cardclip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18"/></clipPath>
    <style>
    text{{font-family:'Bricolage Grotesque',Arial,sans-serif;fill:#F3EEE6}} .mono{{font-family:'Fragment Mono',monospace}} .muted{{fill:#A29C94}} .orangeText{{fill:#FF8A3D}} .small{{font-size:14px}} .tiny{{font-size:11px}}
    .float{{animation:float 4s ease-in-out infinite}} .pulse{{animation:pulse 2.4s ease-in-out infinite}} .spin{{transform-box:fill-box;transform-origin:center;animation:spin 14s linear infinite}} .scan{{animation:scan 4s ease-in-out infinite}} .draw{{stroke-dasharray:600;stroke-dashoffset:600;animation:draw 3s ease forwards}}
    @keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-7px)}}}} @keyframes pulse{{0%,100%{{opacity:.55}}50%{{opacity:1}}}} @keyframes spin{{to{{transform:rotate(360deg)}}}} @keyframes scan{{0%,100%{{transform:translateX(-180px);opacity:0}}40%{{opacity:.8}}70%{{transform:translateX(180px);opacity:0}}}} @keyframes draw{{to{{stroke-dashoffset:0}}}} @keyframes rise{{from{{transform:scaleY(.02);opacity:.2}}to{{transform:scaleY(1);opacity:1}}}} @keyframes pop{{0%{{opacity:0;transform:translateY(12px) scale(.7)}}70%{{transform:translateY(-3px) scale(1.05)}}100%{{opacity:1;transform:translateY(0) scale(1)}}}} @keyframes orbit{{to{{transform:rotate(360deg)}}}}
    @media (prefers-reduced-motion: reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}
    </style></defs><g clip-path="url(#cardclip)"><rect width="{w}" height="{h}" rx="18" fill="url(#bg)"/><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="18" fill="none" stroke="#26292E"/></g>'''
def txt(x,y,s,size=18,fill=None,weight=500,cls=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" class="{cls}"'+(f' fill="{fill}"' if fill else '')+f'>{esc(s)}</text>'
def pill(x,y,s,color="#26292E",fg="#F3EEE6"):
    width=max(52,len(s)*7.3+22)
    return f'<rect x="{x}" y="{y-17}" width="{width}" height="25" rx="12" fill="{color}"/><text x="{x+11}" y="{y}" font-size="11" fill="{fg}" class="mono">{esc(s)}</text>'
def end_svg(s): return s+'</svg>'
def write_card(name, content):
    CARDS.mkdir(parents=True,exist_ok=True); (CARDS/f'{name}.svg').write_text(content,encoding='utf-8')

# ---------- Data ----------
def fallback_data():
    return {"sample":True,"followers":0,"publicRepos":4,"stars":0,"commits":0,"prs":0,"issues":0,"contributedTo":0,"years":1,"contributions":[0]*371,"last60":[0]*60,"languages":{},"avatar":f"https://avatars.githubusercontent.com/{USERNAME}","repos":PROJECTS,"achievements":[]}
def github_data():
    d=fallback_data()
    # Public REST profile data is available even without a token.
    try:
        p=json.loads(req(f"{REST}/users/{USERNAME}")); d.update(followers=p.get("followers",0),publicRepos=p.get("public_repos",0),avatar=p.get("avatar_url",d['avatar']),createdAt=p.get("created_at",""))
        try:
            avatar_bytes=req(f"https://avatars.githubusercontent.com/{USERNAME}?size=256",timeout=8)
            d["avatarData"]="data:image/png;base64,"+base64.b64encode(avatar_bytes).decode()
            from PIL import Image
            from io import BytesIO
            im=Image.open(BytesIO(avatar_bytes)).convert("RGB").resize((30,15))
            d["avatarTiles"]=["#%02X%02X%02X"%im.getpixel((x,y)) for y in range(15) for x in range(30)]
        except Exception: pass
    except Exception as e: print(f"REST GitHub indisponible : {e}",file=sys.stderr)
    if not TOKEN: return d
    query='''query($login:String!){user(login:$login){createdAt followers{totalCount} repositories( first:100, ownerAffiliations:OWNER, privacy:PUBLIC, orderBy:{field:UPDATED_AT,direction:DESC}){totalCount nodes{name stargazerCount primaryLanguage{name} languages(first:20, orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}} totalCommitContributions totalPullRequestContributions totalIssueContributions} repositoriesContributedTo(first:100,includeUserRepositories:false){totalCount}}}'''
    try:
        payload=json.dumps({"query":query,"variables":{"login":USERNAME}}).encode()
        out=json.loads(req(API,{"Authorization":f"Bearer {TOKEN}","Content-Type":"application/json"},payload))['data']['user']
        cal=out['contributionsCollection']['contributionCalendar']; days=[x for wk in cal['weeks'] for x in wk['contributionDays']]
        d.update(sample=False,followers=out['followers']['totalCount'],publicRepos=out['repositories']['totalCount'],stars=sum(x['stargazerCount'] for x in out['repositories']['nodes']),commits=out['contributionsCollection']['totalCommitContributions'],prs=out['contributionsCollection']['totalPullRequestContributions'],issues=out['contributionsCollection']['totalIssueContributions'],contributedTo=out['repositoriesContributedTo']['totalCount'],contributions=[x['contributionCount'] for x in days][-371:],last60=[x['contributionCount'] for x in days][-60:],createdAt=out['createdAt'])
        langs=Counter()
        for repo in out['repositories']['nodes']:
            for edge in repo['languages']['edges']: langs[edge['node']['name']]+=edge['size']
        total=sum(langs.values()) or 1; d['languages']={k:round(v/total*100,1) for k,v in langs.most_common(6)}
    except Exception as e: print(f"GraphQL indisponible, données publiques de base conservées : {e}",file=sys.stderr)
    try:
        page=req(f"https://github.com/{USERNAME}?tab=achievements").decode('utf-8','ignore')
        d['achievements']=re.findall(r'aria-label="([^"]*(?:achievement|Achievement)[^"]*)"',page)[:12]
    except Exception: pass
    d['years']=max(1,datetime.now(timezone.utc).year-int((d.get('createdAt') or '2025')[:4])+1)
    return d

def fetch_icons():
    names={"Python":"python","Jupyter":"jupyter","Redis":"redis","MySQL":"mysql","Git":"git","Docker":"docker","Kubernetes":"kubernetes","AWS":"amazonaws","Zabbix":"zabbix","Java":"openjdk","Spring Boot":"springboot","Angular":"angular","React":"react","Vite":"vite","GitHub":"github","LinkedIn":"linkedin","E-mail":"gmail"}
    try: icons=json.loads(ICONS_FILE.read_text(encoding='utf-8'))
    except Exception: icons={}
    for label,slug in names.items():
        if label in icons and icons[label].get('path'): continue
        if not os.getenv("GITHUB_ACTIONS") and os.getenv("PROFILE_FETCH_ICONS") != "1":
            icons.setdefault(label,{"slug":slug,"path":"","color":"#F3EEE6"})
            continue
        try:
            raw=req(f"https://cdn.jsdelivr.net/npm/simple-icons@v15/icons/{slug}.svg", timeout=3).decode()
            m=re.search(r'<path[^>]*d="([^"]+)"',raw)
            if m: icons[label]={"slug":slug,"path":m.group(1),"color":"#"+re.search(r'<svg[^>]*fill="([0-9A-Fa-f]{6})"',raw).group(1) if re.search(r'<svg[^>]*fill="([0-9A-Fa-f]{6})"',raw) else "#F3EEE6"}
        except Exception: icons.setdefault(label,{"slug":slug,"path":"","color":"#F3EEE6"})
    ICONS_FILE.parent.mkdir(parents=True,exist_ok=True); ICONS_FILE.write_text(json.dumps(icons,ensure_ascii=False,indent=2),encoding='utf-8'); return icons

def logo(icons,label,x,y,size=20,color=None):
    item=icons.get(label,{})
    path=item.get('path','')
    if not path: return f'<circle cx="{x+size/2}" cy="{y+size/2}" r="{size/2}" fill="#34383D"/><text x="{x+size/2}" y="{y+size/2+4}" text-anchor="middle" font-size="10">{esc(label[:1])}</text>'
    c=color or item.get('color','#F3EEE6')
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 24 24"><path d="{esc(path)}" fill="{esc(c)}"/></svg>'

# ---------- Cards ----------
def card_header(d,icons):
    s=svg_start(1280,390,"Profil GitHub de Aya Kmaiti")
    s+= '<circle cx="190" cy="190" r="139" fill="none" stroke="url(#warm)" stroke-width="5" class="spin"/><circle cx="190" cy="190" r="119" fill="none" stroke="#3B3E42" stroke-dasharray="3 7" stroke-width="1.5"/>'
    # weekly halo bars, heat-coded but never inflated
    vals=(d['contributions'][-52:] or [0]*52)
    for i in range(52):
        a=2*math.pi*i/52-math.pi/2; r1=145; r2=155+min(vals[i],8)*2
        x1=190+math.cos(a)*r1; y1=190+math.sin(a)*r1; x2=190+math.cos(a)*r2; y2=190+math.sin(a)*r2
        col=PALETTE['heat'][min(5, int(vals[i]/2))]
        s+=f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="{col}" stroke-width="3" stroke-linecap="round"/>'
    s+='<defs><clipPath id="avatarClip"><circle cx="190" cy="190" r="99"/></clipPath></defs><circle cx="190" cy="190" r="101" fill="#25282C" stroke="#FF8A3D" stroke-width="2"/>'
    if d.get("avatarData"):
        s+=f'<image href="{d["avatarData"]}" x="91" y="91" width="198" height="198" clip-path="url(#avatarClip)" preserveAspectRatio="xMidYMid slice"/><g clip-path="url(#avatarClip)" opacity=".92">'
        tiles=d.get("avatarTiles",[])
        for i,col in enumerate(tiles):
            tx=91+(i%30)*6.6; ty=91+(i//30)*13.2; dx=((i*37)%190)-95; dy=((i*19)%190)-95
            s+=f'<rect x="{tx:.1f}" y="{ty:.1f}" width="6.8" height="13.4" fill="{col}" opacity=".88"><animateTransform attributeName="transform" type="translate" values="{dx} {dy};0 0;0 0;{dx} {dy}" keyTimes="0;.18;.78;1" dur="14s" begin="{(i%37)*.012:.3f}s" repeatCount="indefinite"/></rect>'
        s+='</g><image href="'+d["avatarData"]+'" x="91" y="91" width="198" height="198" clip-path="url(#avatarClip)" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.18;.32;.78;1" dur="14s" repeatCount="indefinite"/></image>'
    else:
        s+='<circle cx="190" cy="190" r="99" fill="#272B30"/><text x="190" y="207" text-anchor="middle" font-size="48" font-weight="800" fill="#FF8A3D">AK</text>'
    s+='<rect x="90" y="90" width="200" height="200" rx="100" fill="none" stroke="#F3EEE6" stroke-opacity=".28"/><rect x="90" y="90" width="200" height="200" rx="100" fill="url(#warm)" opacity=".13" class="scan"/>'
    for i,label in enumerate(["Python","Docker","Kubernetes","Redis","Java","Spring Boot","Angular","React"]):
        a=2*math.pi*i/8-math.pi/2; x=190+math.cos(a)*174-12; y=190+math.sin(a)*174-12
        s+=f'<circle cx="{x+12:.1f}" cy="{y+12:.1f}" r="16" fill="#202327" stroke="#555A60"/>'+logo(icons,label,x,y,19)
    s+=pill(80,355,"EN LIGNE",PALETTE['sage'],'#101312')
    s+=txt(390,55,"~/github $ whoami",15,PALETTE['sage'],500,'mono')+txt(390,132,"Aya Kmaiti",70,None,800)
    roles=["Ingénieure Data Science & IA","MLOps & Cloud Builder","Développeuse Full-Stack","Étudiante en 3ᵉ année DS & IA"]
    for ri,role in enumerate(roles):
        s+=f'<text x="392" y="174" font-size="22" class="mono orangeText" opacity="{1 if ri==0 else 0}">{esc(role)}<animate attributeName="opacity" values="{1 if ri==0 else 0};1;0;0;{1 if ri==0 else 0}" keyTimes="0;.08;.22;.92;1" dur="16s" begin="{ri*4}s" repeatCount="indefinite"/></text>'
    s+=txt(392,218,"⌖  Casablanca, Maroc",17,PALETTE['muted'])
    s+=txt(392,249,"▣  Université Mundiapolis · Data Science & IA",17,PALETTE['muted'])+txt(392,267,PROFILE_INFO['school_years'],11,PALETTE['muted'],500,'mono')
    s+=txt(392,294,"↗  En apprentissage : MLOps, Kubernetes, tests automatisés",16,PALETTE['muted'])
    s+=pill(392,335,d['followers'].__str__()+" abonnés")+pill(510,335,str(d['stars'])+" étoiles")+pill(608,335,str(d['publicRepos'])+" dépôts")+pill(720,335,str(sum(d['contributions']))+" contributions")
    s+=pill(1000,55,PROFILE_INFO['availability'],"#2E4429",PALETTE['sage'])
    s+=txt(390,365,"Les modèles du notebook à la production.",15,PALETTE['muted'],500,'mono')
    s+=txt(1080,378,"DONNÉES DÉMO" if d['sample'] else "DONNÉES GITHUB",10,PALETTE['muted'],500,'mono')
    s+='</svg>'
    return s

def card_about():
    s=svg_start(1280,600,"À propos de Aya sous forme de conversation")
    s+=txt(40,52,"02 / À PROPOS",13,PALETTE['orange'],700,'mono')+txt(40,94,"Une conversation, plutôt qu'une bio.",30,None,700)
    s+='<circle cx="77" cy="143" r="18" fill="#35393E"/><text x="77" y="149" text-anchor="middle" font-size="14">A</text><circle cx="94" cy="158" r="5" fill="#8FD694"/>'
    s+=txt(110,148,"Aya",16,None,700)+txt(110,168,"en ligne · répond généralement en un commit",11,PALETTE['muted'],500,'mono')
    qa=[("Qui es-tu ?","Aya, étudiante en 3ᵉ année Data Science & IA. Je fais passer les modèles du notebook à la production."),("Tu travailles sur quoi en ce moment ?","Le déploiement de modèles : Docker, Redis, Kubernetes, et la supervision avec Zabbix sur AWS."),("Et côté web ?","Du full-stack : Spring Boot et Angular pour E-Bank, React et Vite pour StudyMate AI."),("Un projet dont tu es fière ?","Mon API Iris conteneurisée : images optimisées, scan Trivy, compteur Redis persistant."),("Tu apprends quoi ?","Le MLOps et les tests automatisés."),("Ton outil préféré ?",PROFILE_INFO['preferred_tool']),("Tu cherches quoi ?",PROFILE_INFO['looking']),("On discute ?","Avec plaisir : écris-moi par mail ou sur LinkedIn.")]
    for i,(q,a) in enumerate(qa):
        y=212+i*45
        s+=f'<g style="animation:pop .55s ease both;animation-delay:{i*.22}s"><rect x="42" y="{y-22}" width="350" height="31" rx="13" fill="#282C31"/><text x="58" y="{y-2}" font-size="14">{esc(q)}</text><circle cx="502" cy="{y-7}" r="3" fill="#FF8A3D"><animate attributeName="cy" values="{y-7};{y-13};{y-7}" dur=".6s" repeatCount="indefinite"/></circle><circle cx="511" cy="{y-7}" r="3" fill="#FF8A3D"><animate attributeName="cy" values="{y-7};{y-13};{y-7}" dur=".6s" begin=".15s" repeatCount="indefinite"/></circle><circle cx="520" cy="{y-7}" r="3" fill="#FF8A3D"><animate attributeName="cy" values="{y-7};{y-13};{y-7}" dur=".6s" begin=".3s" repeatCount="indefinite"/></circle><rect x="530" y="{y-22}" width="705" height="31" rx="13" fill="#FF8A3D"/><text x="548" y="{y-2}" font-size="13" fill="#171310">{esc(a[:92]+('…' if len(a)>92 else ''))}</text></g>'
    s+=txt(42,578,"Les réponses longues sont volontairement condensées pour rester lisibles dans la carte.",11,PALETTE['muted'],400,'mono')
    return end_svg(s)

def card_stack(icons):
    s=svg_start(1280,500,"Stack technique")+txt(40,52,"03 / STACK TECHNIQUE",13,PALETTE['orange'],700,'mono')+txt(40,94,"Des outils, trois terrains de jeu.",30,None,700)
    centers=[230,640,1050]; colors=[PALETTE['orange'],PALETTE['sage'],PALETTE['blush']]
    for ri,(title,items) in enumerate(TOOLS):
        cx=centers[ri]; cy=300
        s+=txt(cx-112,150,title,16,colors[ri],700,'mono')
        s+=f'<ellipse cx="{cx}" cy="315" rx="155" ry="64" fill="none" stroke="{colors[ri]}" stroke-opacity=".5" stroke-width="2" transform="rotate(-13 {cx} 315)"/>'
        for i,item in enumerate(items):
            a=2*math.pi*i/len(items)-math.pi/2; x=cx+math.cos(a)*128; y=cy+math.sin(a)*54
            z=.78+(.22*(1+math.sin(a)))/2; r=35*z
            s+=f'<g class="float" style="animation-delay:{i*.17}s"><ellipse cx="{x:.1f}" cy="{y+30:.1f}" rx="{r:.1f}" ry="9" fill="#000" opacity=".35" filter="url(#shadow)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#cream)" stroke="#fff" stroke-opacity=".65"/><ellipse cx="{x-r*.32:.1f}" cy="{y-r*.42:.1f}" rx="{r*.22:.1f}" ry="{r*.12:.1f}" fill="#fff" opacity=".8"/>'
            s+=logo(icons,item,x-r*.48,y-r*.48,r*.96)
            s+='</g>'
    s+=txt(40,466,"15 technologies · liste centralisée dans render.py · aucun outil ajouté sans validation",12,PALETTE['muted'],500,'mono')
    return end_svg(s)

def card_stats(d):
    s=svg_start(630,330,"Statistiques GitHub")+txt(28,42,"04 / GITHUB STATS",12,PALETTE['orange'],700,'mono')+txt(28,78,"Une progression qui se construit.",22,None,700)
    vals=[d['commits'],d['prs'],d['issues'],d['stars'],d['publicRepos']]; labels=["Commits","PR","Issues","Étoiles","Dépôts"]
    mx=max(vals+[1]);
    for i,(v,l) in enumerate(zip(vals,labels)):
        x=45+i*98; h=115*(math.log1p(v)/math.log1p(mx)) if v else 4; y=250-h
        s+=f'<path d="M{x} 250 l18 -10 62 0 -18 10z" fill="#8A5A36"/><rect x="{x}" y="{y:.1f}" width="62" height="{h:.1f}" fill="url(#orange)" style="transform-origin:bottom;animation:rise 1s ease both;animation-delay:{i*.15}s"/><path d="M{x} {y:.1f} l18 -10 62 0 -18 10z" fill="#FFD45C"/>'
        s+=txt(x+31,y-9,str(v),13,None,700,'mono')+f'<text x="{x+31}" y="274" text-anchor="middle" font-size="11" class="muted">{l}</text>'
    score=d['commits']; rank="S" if score>=1000 else "A+" if score>=500 else "A" if score>=250 else "A−" if score>=100 else "B+" if score>=50 else "B" if score>=25 else "—"
    s+='<circle cx="570" cy="132" r="31" fill="url(#warm)" stroke="#FFE9A8" stroke-width="2"/><circle cx="570" cy="132" r="25" fill="none" stroke="#5A4326" stroke-width="1.5"/><text x="570" y="139" text-anchor="middle" font-size="20" font-weight="800" fill="#241B10">'+rank+'</text>'+txt(570,178,"RANG",9,PALETTE['muted'],500,'mono')
    s+=txt(28,310,"DONNÉES DÉMO" if d['sample'] else "DONNÉES GITHUB",9,PALETTE['muted'],500,'mono')
    return end_svg(s)

def card_languages(d):
    s=svg_start(630,330,"Langages les plus utilisés")+txt(28,42,"LANGAGES LES PLUS UTILISÉS",12,PALETTE['orange'],700,'mono')
    langs=d['languages'] or {"Python":45,"Java":30,"JavaScript":25}; colors=[PALETTE['orange'],PALETTE['sage'],PALETTE['butter'],PALETTE['blush'],"#B7AD9E","#7C8C9C"]
    cx,cy,r=170,190,88; start=-math.pi/2
    for i,(name,pct) in enumerate(list(langs.items())[:6]):
        angle=2*math.pi*pct/100; end=start+angle; large=1 if angle>math.pi else 0
        x1=cx+r*math.cos(start); y1=cy+r*math.sin(start); x2=cx+r*math.cos(end); y2=cy+r*math.sin(end)
        s+=f'<path d="M{cx} {cy} L{x1:.2f} {y1:.2f} A{r} {r} 0 {large} 1 {x2:.2f} {y2:.2f}Z" fill="{colors[i%len(colors)]}" stroke="#0F1012" stroke-width="3"><animate attributeName="opacity" values=".55;1;.55" dur="5s" repeatCount="indefinite" begin="{i*.4}s"/></path>'
        start=end
        yy=118+i*34; s+=f'<circle cx="330" cy="{yy-4}" r="5" fill="{colors[i%len(colors)]}"/>'+txt(346,yy,name,14)+txt(575,yy,f"{pct:.1f}%",12,PALETTE['muted'],500,'mono')
    s+='<circle cx="170" cy="190" r="48" fill="#17191C"/><text x="170" y="186" text-anchor="middle" font-size="12" class="muted">CODE</text><text x="170" y="205" text-anchor="middle" font-size="18" font-weight="700">&amp; data</text>'
    return end_svg(s)

def card_streak(d):
    vals=d['contributions']; total=sum(vals); current=0
    for v in reversed(vals):
        if v>0: current+=1
        else: break
    longest=run=0
    for value in vals:
        run=run+1 if value>0 else 0
        longest=max(longest,run)
    s=svg_start(1280,230,"Série de contributions")+txt(40,48,"05 / SÉRIE DE CONTRIBUTIONS",13,PALETTE['orange'],700,'mono')
    blocks=[("Contributions",str(total),"sur la période affichée"),("Série actuelle",str(current)+" jours","jours consécutifs"),("Plus longue série",str(longest)+" jours","estimation sur les données disponibles")]
    for i,(a,b,c) in enumerate(blocks):
        x=55+i*405
        s+=f'<rect x="{x}" y="80" width="360" height="112" rx="16" fill="#191C20" stroke="#30343A"/><text x="{x+22}" y="111" font-size="13" class="muted">{a}</text><text x="{x+22}" y="158" font-size="34" font-weight="800" fill="{[PALETTE["orange"],PALETTE["butter"],PALETTE["sage"]][i]}">{esc(b)}</text><text x="{x+22}" y="180" font-size="11" class="muted">{esc(c)}</text>'
    return end_svg(s)

def card_tetris(d):
    s=svg_start(1280,330,"Calendrier de contributions GitHub")+txt(40,42,"06 / CONTRIBUTION TETRIS",13,PALETTE['orange'],700,'mono')
    vals=(d['contributions'] or [0]*371)[-371:]; vals=[0]*(371-len(vals))+vals
    for i,v in enumerate(vals):
        col=i//7; row=i%7; x=82+col*21; y=82+row*24
        c=PALETTE['heat'][min(5,int(v/2))]
        s+=f'<rect x="{x}" y="{y}" width="15" height="17" rx="3" fill="{c}" opacity=".95"><animate attributeName="y" values="{y-35};{y+3};{y}" dur=".55s" begin="{col*.025+row*.01:.2f}s" repeatCount="1" fill="freeze"/><animate attributeName="opacity" values="0;.95" dur=".45s" begin="{col*.025:.2f}s" fill="freeze"/></rect>'
    for i,m in enumerate(["jan.","fév.","mar.","avr.","mai","juin","juil.","août","sept.","oct.","nov.","déc."]):
        s+=txt(82+i*91,70,m,10,PALETTE['muted'],500,'mono')
    for i,l in enumerate(["lun.","mer.","ven."]): s+=txt(32,115+i*48,l,10,PALETTE['muted'],500,'mono')
    s+=txt(82,286,"Moins",10,PALETTE['muted'])
    for i,c in enumerate(PALETTE['heat']): s+=f'<rect x="125" y="274" width="13" height="13" rx="2" fill="{c}"/>' .replace('x="125"',f'x="{125+i*18}"')
    s+=txt(245,286,"Plus",10,PALETTE['muted'])+txt(1030,286,"Les cases représentent les jours de contribution.",11,PALETTE['muted'])
    return end_svg(s)

def card_activity(d):
    s=svg_start(1280,280,"Activité des 60 derniers jours")+txt(40,43,"07 / ACTIVITÉ DE CONTRIBUTION",13,PALETTE['orange'],700,'mono')
    vals=(d['last60'] or [0]*60); mx=max(vals+[1])
    s+='<path d="M70 222 H1200 M70 182 H1200 M70 142 H1200" stroke="#2A2D31" stroke-dasharray="3 8"/>'
    pts=[]
    for i,v in enumerate(vals):
        x=80+i*18.5; y=218-(v/mx)*112; pts.append((x,y))
    if pts:
        path='M '+' L '.join(f'{x:.1f} {y:.1f}' for x,y in pts)
        s+=f'<path d="{path} L {pts[-1][0]} 224 L {pts[0][0]} 224 Z" fill="url(#orange)" opacity=".28"/><path d="{path}" fill="none" stroke="url(#warm)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" class="draw"/><circle r="6" fill="#FFD45C"><animateMotion dur="8s" repeatCount="indefinite" path="{path[2:]}"/></circle>'
    peak=max(vals) if vals else 0; s+=pill(1030,70,f"Pic : {peak} contribution(s)","#3B2B20",PALETTE['butter'])
    return end_svg(s)

def card_trophies(d):
    s=svg_start(1280,330,"Salle des trophées")+txt(40,43,"08 / SALLE DES TROPHÉES",13,PALETTE['orange'],700,'mono')
    metrics=[("Commits",d['commits'],[25,100,250]),("Étoiles",d['stars'],[1,5,20]),("Pull requests",d['prs'],[1,5,20]),("Dépôts",d['publicRepos'],[5,10,25]),("Abonnés",d['followers'],[1,10,50]),("Issues",d['issues'],[1,5,20]),("Ancienneté",d['years'],[1,2,4])]
    for i,(name,v,t) in enumerate(metrics):
        x=48+i*174; tier=3 if v>=t[2] else 2 if v>=t[1] else 1 if v>=t[0] else 0; col=["#555A60","#B87942","#B9C1CA","#F4C95D"][tier]
        s+=f'<ellipse cx="{x+55}" cy="250" rx="54" ry="12" fill="#000" opacity=".4" filter="url(#shadow)"/><path d="M{x+24} 214 L{x+86} 214 L{x+79} 248 L{x+31} 248Z" fill="#34383E"/><ellipse cx="{x+55}" cy="214" rx="31" ry="9" fill="#4A4E54"/><path d="M{x+39} 104 L{x+71} 104 L{x+84} 156 L{x+26} 156Z" fill="{col}"/><ellipse cx="{x+55}" cy="104" rx="16" ry="8" fill="#FFF2CF"/><ellipse cx="{x+55}" cy="156" rx="29" ry="10" fill="{col}"/><text x="{x+55}" y="140" text-anchor="middle" font-size="15" font-weight="800" fill="#241B10">{'S' if tier==3 else 'A' if tier==2 else 'B' if tier==1 else '—'}</text>'
        s+=f'<text x="{x+55}" y="278" text-anchor="middle" font-size="12">{esc(name)}</text><text x="{x+55}" y="298" text-anchor="middle" font-size="11" class="muted">{v} / {t[min(tier,2)]}</text><rect x="{x+12}" y="307" width="86" height="5" rx="3" fill="#34383E"/><rect x="{x+12}" y="307" width="{86*min(1,v/max(t[min(tier,2)],1)):.1f}" height="5" rx="3" fill="{col}"/>'
    return end_svg(s)

def card_achievements(d):
    s=svg_start(1280,220,"Succès GitHub")+txt(40,44,"09 / SUCCÈS GITHUB",13,PALETTE['orange'],700,'mono')
    names=d['achievements'][:6]
    if not names: names=["Pull Shark : fusionne une pull request","YOLO : fusionne une pull request sans revue","Pair Extraordinaire : contribue en équipe"]
    for i in range(6):
        x=90+i*205; earned=i<len(names); col=[PALETTE['orange'],PALETTE['sage'],PALETTE['butter']][i%3] if earned else "#4A4E54"
        s+=f'<polygon points="{x},91 {x+48},63 {x+96},91 {x+96},147 {x+48},175 {x},147" fill="{col}" opacity="{1 if earned else .3}" stroke="#F3EEE6" stroke-opacity=".3"/><text x="{x+48}" y="126" text-anchor="middle" font-size="22" fill="#17191C">{"✦" if earned else "🔒"}</text><text x="{x+48}" y="197" text-anchor="middle" font-size="10" class="muted">{esc(names[i][:24] if earned else ["Pull Shark","YOLO","Pair Extraordinaire","Quickdraw","Galaxy Brain","Starstruck"][i])}</text>'
    return end_svg(s)

def card_domains(icons):
    s=svg_start(1280,310,"Domaines d'expertise")+txt(40,42,"10 / DOMAINES D'EXPERTISE",13,PALETTE['orange'],700,'mono')
    data=[("IA & MLOps",["Du modèle à l'API","conteneurisée et testée."],"#FF8A3D",["Python","Docker","Redis"]),("Cloud & DevOps",["Conteneurs, orchestration","et supervision."],"#FF9EB1",["Kubernetes","AWS","Zabbix"]),("Back-end",["API REST sécurisées,","JPA et MySQL."],"#8FD694",["Java","Spring Boot","MySQL"]),("Front-end",["Interfaces claires pour","les applications IA et métier."],"#FFD45C",["React","Angular","Vite"])]
    for i,(title,desc,c,chips) in enumerate(data):
        x=40+i*305
        s+=f'<rect x="{x}" y="75" width="285" height="195" rx="18" fill="{c}"/><circle cx="{x+235}" cy="125" r="58" fill="#17191C" opacity=".09"/><text x="{x+18}" y="119" font-size="22" font-weight="800" fill="#17191C">{esc(title)}</text><text x="{x+18}" y="153" font-size="13" fill="#17191C">{esc(desc[0])}</text><text x="{x+18}" y="171" font-size="13" fill="#17191C">{esc(desc[1])}</text>'
        for j,ch in enumerate(chips):
            xx=x+18+j*82; s+=f'<rect x="{xx}" y="215" width="76" height="25" rx="12" fill="#17191C" opacity=".13"/><text x="{xx+38}" y="232" text-anchor="middle" font-size="10" fill="#17191C">{esc(ch)}</text>'
    return end_svg(s)

def card_projects(icons):
    import textwrap
    s=svg_start(1280,430,"Projets épinglés")+txt(40,42,"11 / PROJETS ÉPINGLÉS",13,PALETTE['orange'],700,'mono')
    for i,p in enumerate(PROJECTS):
        x=40+(i%2)*610; y=72+(i//2)*170
        lines=textwrap.wrap(p["desc"],width=72)[:2]
        line1=lines[0] if lines else ""; line2=lines[1] if len(lines)>1 else ""
        s+=f'<a xlink:href="{esc(p["url"])}"><rect x="{x}" y="{y}" width="580" height="148" rx="17" fill="{p["color"]}"/><text x="{x+20}" y="{y+34}" font-size="19" font-weight="800" fill="#17191C">{esc(p["name"])}</text><rect x="{x+490}" y="{y+15}" width="68" height="22" rx="11" fill="#17191C" opacity=".15"/><text x="{x+524}" y="{y+30}" text-anchor="middle" font-size="10" fill="#17191C">PUBLIC</text><text x="{x+20}" y="{y+65}" font-size="13" fill="#17191C">{esc(line1)}</text><text x="{x+20}" y="{y+84}" font-size="13" fill="#17191C">{esc(line2)}</text><rect x="{x+20}" y="{y+105}" width="78" height="24" rx="12" fill="#17191C" opacity=".15"/><text x="{x+59}" y="{y+121}" text-anchor="middle" font-size="11" fill="#17191C">{esc(p["lang"])}</text><text x="{x+115}" y="{y+121}" font-size="11" fill="#17191C">{esc(' · '.join(p['tech']))}</text></a>'
    return end_svg(s)

def card_links():
    s=svg_start(1280,190,"Liens et contact")+txt(40,42,"12 / RESTONS EN CONTACT",13,PALETTE['orange'],700,'mono')
    links=[("GitHub",f"https://github.com/{USERNAME}"),("LinkedIn",PROFILE_INFO['linkedin']),("E-mail",("mailto:"+PROFILE_INFO['email']) if PROFILE_INFO['email'] else ""),("Kaggle",PROFILE_INFO['kaggle']),("Hugging Face",PROFILE_INFO['huggingface']),("Docker Hub",PROFILE_INFO['dockerhub']),("Portfolio",PROFILE_INFO['portfolio'])]
    active=[x for x in links if x[1]]; n=len(active)
    gap=0 if n==7 else 14
    width=(171.4 if n==7 else min(240,(1200-(n-1)*gap)/max(n,1)))
    total=n*width+(n-1)*gap; start=(1280-total)/2
    for i,(name,url) in enumerate(active):
        x=start+i*(width+gap); s+=f'<a xlink:href="{esc(url)}"><rect x="{x:.1f}" y="75" width="{width:.1f}" height="44" rx="14" fill="#202328" stroke="#464B52"/><text x="{x+width/2:.1f}" y="103" text-anchor="middle" font-size="14" font-weight="700">{esc(name)}</text><rect x="{x+12:.1f}" y="125" width="{width-24:.1f}" height="2" rx="1" fill="url(#warm)" filter="url(#glow)"/></a>'
    s+=txt(640,164,"Merci de votre visite — construisons quelque chose qui passe à l'échelle.",13,PALETTE['muted'],500,'mono')
    return end_svg(s)

FONT_CACHE = {}
FONT_URLS = {
    "Bricolage Grotesque 500": "https://cdn.jsdelivr.net/npm/@fontsource/bricolage-grotesque@5.2.6/files/bricolage-grotesque-latin-500-normal.woff2",
    "Bricolage Grotesque 700": "https://cdn.jsdelivr.net/npm/@fontsource/bricolage-grotesque@5.2.6/files/bricolage-grotesque-latin-700-normal.woff2",
    "Bricolage Grotesque 800": "https://cdn.jsdelivr.net/npm/@fontsource/bricolage-grotesque@5.2.6/files/bricolage-grotesque-latin-800-normal.woff2",
    "Fragment Mono 400": "https://cdn.jsdelivr.net/npm/@fontsource/fragment-mono@5.2.6/files/fragment-mono-latin-400-normal.woff2",
}
REQUIRED_GLYPHS = "é è ê à â ù û ô î ï ç œ É À Ç — … ’ « »"
def subset_font(label, chars):
    cache_key=label+":"+str(hash("".join(sorted(set(chars+REQUIRED_GLYPHS)))))
    if cache_key in FONT_CACHE: return FONT_CACHE[cache_key]
    if not os.getenv("GITHUB_ACTIONS") and os.getenv("PROFILE_FETCH_FONTS") != "1": return None
    try:
        from io import BytesIO
        from fontTools.ttLib import TTFont
        from fontTools import subset
        raw=req(FONT_URLS[label],timeout=8)
        font=TTFont(BytesIO(raw))
        options=subset.Options(); options.flavor="woff"; options.layout_features=["*"]
        sub=subset.Subsetter(options=options); sub.populate(unicodes={ord(c) for c in set(chars+REQUIRED_GLYPHS)})
        sub.subset(font)
        out=BytesIO(); font.save(out); payload=out.getvalue()
        # hmtx is read from the subset font so measured advances match embedded glyphs.
        metrics={}
        cmap={}
        for table in font["cmap"].tables:
            cmap.update(table.cmap)
        upm=font["head"].unitsPerEm
        for ch,glyph in cmap.items():
            if glyph in font["hmtx"].metrics: metrics[ch]=font["hmtx"].metrics[glyph][0]/upm
        result=(base64.b64encode(payload).decode(),metrics)
        FONT_CACHE[cache_key]=result; return result
    except Exception as e:
        print(f"Police {label} non intégrée (repli système) : {e}",file=sys.stderr); return None

def embed_subset_fonts(svg):
    # Subset independently for each card; preserve exact glyph coverage for French copy.
    import xml.etree.ElementTree as ET
    root=ET.fromstring(svg)
    chars="".join(root.itertext())+"".join(str(v) for el in root.iter() for v in el.attrib.values())
    faces=[]
    for label,family,weight in [("Bricolage Grotesque 500","Bricolage Grotesque","500"),("Bricolage Grotesque 700","Bricolage Grotesque","700"),("Bricolage Grotesque 800","Bricolage Grotesque","800"),("Fragment Mono 400","Fragment Mono","400")]:
        result=subset_font(label,chars)
        if result:
            encoded,_=result
            faces.append(f"@font-face{{font-family:'{family}';font-style:normal;font-weight:{weight};src:url(data:font/woff;base64,{encoded}) format('woff')}}")
    if faces:
        style=next((el for el in root.iter() if el.tag.endswith('style')),None)
        if style is not None: style.text="\n".join(faces)+"\n"+(style.text or "")
    # Measure every text run with the embedded subset's hmtx advance widths.
    # Store the exact natural width as data-layout-width for QA and future line wrapping.
    default=subset_font("Bricolage Grotesque 500",chars)
    if default:
        _,metrics=default
        for el in root.iter():
            if el.tag.endswith('text') and el.text:
                size=float(el.attrib.get('font-size','16'))
                family=el.attrib.get('class','')
                if 'mono' in family:
                    mono=subset_font("Fragment Mono 400",chars)
                    met=mono[1] if mono else metrics
                else:
                    weight=el.attrib.get('font-weight','500')
                    selected=subset_font("Bricolage Grotesque "+(weight if weight in ('500','700','800') else '500'),chars)
                    met=selected[1] if selected else metrics
                width=sum(met.get(ord(c),.56) for c in el.text)*size
                el.set('data-layout-width',f'{width:.2f}')
    return ET.tostring(root,encoding='unicode')

def write_support_files():
    """Keep README/workflow present when bootstrapping a fresh profile repository."""
    readme = ROOT / "README.md"
    workflow = ROOT / ".github" / "workflows" / "profile-cards.yml"
    if not readme.exists():
        readme.write_text("<!-- README du profil : voir la version fournie avec le projet. -->\n", encoding="utf-8")
    if not workflow.exists():
        workflow.parent.mkdir(parents=True, exist_ok=True)
        workflow.write_text("name: Actualiser les cartes\non:\n  workflow_dispatch:\n  schedule:\n    - cron: '17 4 * * *'\npermissions:\n  contents: write\njobs:\n  render:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - run: pip install fonttools pillow brotli\n      - run: python profile/render.py\n        env:\n          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}\n          PROFILE_TOKEN: ${{ secrets.PROFILE_TOKEN }}\n", encoding="utf-8")

def main():
    write_support_files()
    CARDS.mkdir(parents=True,exist_ok=True)
    d=github_data(); icons=fetch_icons()
    renderers=[("01-header",lambda:card_header(d,icons)),("02-about",card_about), ("03-stack",lambda:card_stack(icons)),("04a-stats",lambda:card_stats(d)),("04b-languages",lambda:card_languages(d)),("05-streak",lambda:card_streak(d)),("06-contributions",lambda:card_tetris(d)),("07-activity",lambda:card_activity(d)),("08-trophies",lambda:card_trophies(d)),("09-achievements",lambda:card_achievements(d)),("10-domains",lambda:card_domains(icons)),("11-projects",lambda:card_projects(icons)),("12-links",card_links)]
    for name,fn in renderers:
        content=fn()
        if d['sample'] and name not in ("01-header","04a-stats"):
            content=content.replace('</svg>', '<g><rect x="1040" y="13" width="220" height="19" rx="9" fill="#34251D"/><text x="1150" y="26" text-anchor="middle" font-size="9" fill="#FFB36D" class="mono">DONNÉES DE SECOURS / DÉMO</text></g></svg>')
        content=embed_subset_fonts(content)
        if STATIC:
            content=re.sub(r'<animate(?:Motion|Transform)?\b[^>]*/>','',content)
            content=re.sub(r'<animate\b[^>]*>.*?</animate>','',content,flags=re.S)
            content=content.replace('animation:','--static-animation:')
            content=content.replace('opacity=".92"','opacity="0"')
            content=content.replace('opacity="0"><image','opacity="1"><image')
            content=content.replace('opacity="0">Ingénieure','opacity="1">Ingénieure')
        # XML well-formedness check before writing.
        import xml.etree.ElementTree as ET
        ET.fromstring(content)
        write_card(name,content)
    print(f"{len(renderers)} cartes SVG générées dans {CARDS} ({'statique' if STATIC else 'animé'}).")
    print("Source des statistiques : "+("données d'exemple explicitement signalées" if d['sample'] else "GitHub GraphQL / REST"))
if __name__=="__main__": main()
