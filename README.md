<div align="center">
  <img src="aya-profile/profile/cards/01-header.svg" width="100%" alt="En-tÃªte animÃ© prÃ©sentant Aya Kmaiti, Ã©tudiante en Data Science et Intelligence Artificielle, ses compÃ©tences et ses statistiques GitHub" />
  <br />
  <img src="https://komarev.com/ghpvc/?username=Ayakmaiti&color=FF8A3D&style=flat-square" alt="Nombre de visites du profil GitHub dâ€™Aya Kmaiti" />
  <br />
  <img src="aya-profile/profile/cards/02-about.svg" width="100%" alt="PrÃ©sentation d'Aya sous forme de conversation en franÃ§ais" />
  <br />
  <img src="aya-profile/profile/cards/03-stack.svg" width="100%" alt="Stack technique animÃ©e : intelligence artificielle, donnÃ©es, cloud, DevOps et dÃ©veloppement" />
  <br />
  <a href="https://github.com/Ayakmaiti"><img src="aya-profile/profile/cards/04a-stats.svg" width="49%" alt="Statistiques GitHub : commits, pull requests, issues, Ã©toiles et dÃ©pÃ´ts" /></a>
  <img src="aya-profile/profile/cards/04b-languages.svg" width="49%" alt="RÃ©partition des langages de programmation utilisÃ©s dans les dÃ©pÃ´ts GitHub" />
  <br />
  <img src="aya-profile/profile/cards/05-streak.svg" width="100%" alt="SÃ©rie de contributions GitHub : total, sÃ©rie actuelle et plus longue sÃ©rie" />
  <br />
  <img src="aya-profile/profile/cards/06-contributions.svg" width="100%" alt="Calendrier annuel des contributions GitHub en grille thermique" />
  <br />
  <img src="aya-profile/profile/cards/07-activity.svg" width="100%" alt="Ã‰volution de l'activitÃ© de contribution sur les soixante derniers jours" />
  <br />
  <img src="aya-profile/profile/cards/08-trophies.svg" width="100%" alt="TrophÃ©es GitHub classÃ©s selon les commits, Ã©toiles, pull requests, dÃ©pÃ´ts, abonnÃ©s, issues et anciennetÃ©" />
  <br />
  <img src="aya-profile/profile/cards/09-achievements.svg" width="100%" alt="SuccÃ¨s GitHub obtenus ou objectifs de badges Ã  dÃ©bloquer" />
  <br />
  <img src="aya-profile/profile/cards/10-domains.svg" width="100%" alt="Domaines d'expertise : IA et MLOps, Cloud et DevOps, back-end et front-end" />
  <br />
  <img src="aya-profile/profile/cards/11-projects.svg" width="100%" alt="Quatre projets Ã©pinglÃ©s : API Iris, StudyMate AI, E-Bank et Spring MVC" />
  <br />
  <img src="aya-profile/profile/cards/12-links.svg" width="100%" alt="Liens vers GitHub, LinkedIn et les moyens de contact d'Aya Kmaiti" />
</div>

---

### Configuration avant publication

Modifier les champs `PROFILE_INFO` au dÃ©but de `profile/render.py` :

- `school_years` : annÃ©es exactes du cursus ;
- `email` et `linkedin` : coordonnÃ©es rÃ©elles ;
- `looking` : domaine et date de disponibilitÃ© ;
- `preferred_tool` : outil favori et courte phrase personnelle ;
- `kaggle`, `huggingface`, `dockerhub`, `portfolio` : liens facultatifs (laisser vides pour les masquer).

La quatriÃ¨me carte projet est provisoirement `Spring-MVC-avec-Thymeleaf`. Elle pourra Ãªtre remplacÃ©e par AWS/Zabbix ou Kubernetes lorsque le dÃ©pÃ´t correspondant contiendra les fichiers du projet et une description validÃ©e.

### GÃ©nÃ©ration locale

```bash
python -m pip install fonttools pillow
GITHUB_TOKEN="<votre-token>" python profile/render.py
```

Pour une gÃ©nÃ©ration sans animations SMIL :

```bash
STATIC=1 python profile/render.py
```

Les statistiques de contributions nÃ©cessitent un token GitHub. Sans token ou si l'API est indisponible, les cartes utilisent des donnÃ©es d'exemple explicitement marquÃ©es ; elles ne sont pas prÃ©sentÃ©es comme des statistiques rÃ©elles.

### GitHub Actions

Le workflow `profile-cards.yml` actualise les cartes chaque jour, Ã  la demande et lors des changements sous `profile/`. Dans **Settings â†’ Actions â†’ General â†’ Workflow permissions**, sÃ©lectionner **Read and write permissions**.

Secrets :

- `PROFILE_TOKEN` (facultatif, recommandÃ©) : PAT personnel avec la permission `read:user`, utilisÃ© en prioritÃ© pour les contributions privÃ©es ;
- aucun secret obligatoire : `GITHUB_TOKEN` est fourni automatiquement par Actions et couvre les donnÃ©es publiques accessibles au workflow.

Les images sont des SVG autonomes : aucun JavaScript n'est utilisÃ©. Les animations CSS/SMIL respectent `prefers-reduced-motion`. Les cartes sont contrÃ´lÃ©es pour Ãªtre du XML SVG valide avant Ã©criture.

